//! Operasi diskret untuk praktikum SPS. Indeks pertama adalah n = 0.
use numpy::PyReadonlyArray1;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use rustfft::{num_complex::Complex, FftPlanner};
use std::{
    f64::consts::{PI, TAU},
    fs::File,
    io::{BufWriter, Write},
};

fn check(x: &[f64]) -> PyResult<()> {
    if x.is_empty() || x.iter().any(|v| !v.is_finite()) {
        return Err(PyValueError::new_err(
            "Masukan harus berisi angka berhingga.",
        ));
    }
    Ok(())
}

#[pyfunction]
fn gabung(x: Vec<f64>, z: Vec<f64>) -> PyResult<(Vec<f64>, Vec<f64>, Vec<f64>)> {
    check(&x)?;
    check(&z)?;
    if x.len() != z.len() {
        return Err(PyValueError::new_err("Panjang kedua sinyal harus sama."));
    }
    let mut sum = Vec::new();
    let mut diff = Vec::new();
    let mut prod = Vec::new();
    for (a, b) in x.iter().zip(z) {
        sum.push(a + b);
        diff.push(a - b);
        prod.push(a * b);
    }
    Ok((sum, diff, prod))
}

fn linear(x: &[f64], h: &[f64]) -> Vec<f64> {
    let mut y = vec![0.; x.len() + h.len() - 1];
    for (i, a) in x.iter().enumerate() {
        for (j, b) in h.iter().enumerate() {
            y[i + j] += a * b;
        }
    }
    y
}

#[pyfunction]
fn conv_vec(x: Vec<f64>, h: Vec<f64>) -> PyResult<Vec<f64>> {
    check(&x)?;
    check(&h)?;
    Ok(linear(&x, &h))
}

#[pyfunction]
fn convolve(x: PyReadonlyArray1<'_, f64>, h: PyReadonlyArray1<'_, f64>) -> PyResult<Vec<f64>> {
    let x = x.as_slice()?;
    let h = h.as_slice()?;
    check(x)?;
    check(h)?;
    Ok(linear(x, h))
}

type Parts = (Vec<f64>, Vec<f64>);
#[pyfunction]
fn transform(re: Vec<f64>, im: Vec<f64>, inverse: bool) -> PyResult<Parts> {
    check(&re)?;
    check(&im)?;
    let n = re.len();
    if n != im.len() {
        return Err(PyValueError::new_err("Dimensi kompleks tidak sama."));
    }
    let scale = if inverse { 1.0 / n as f64 } else { 1.0 };
    let sign = if inverse { 1.0 } else { -1.0 };
    let mut out = Vec::with_capacity(n);
    for k in 0..n {
        let mut s = Complex::new(0., 0.);
        for j in 0..n {
            let angle = sign * TAU * (j as f64) * (k as f64) / (n as f64);
            s += Complex::new(re[j], im[j]) * Complex::from_polar(1., angle);
        }
        out.push((s.re * scale, s.im * scale));
    }
    Ok(out.into_iter().unzip())
}

fn fft_core(x: &[f64]) -> PyResult<Parts> {
    check(x)?;
    let mut a: Vec<_> = x.iter().map(|v| Complex::new(*v, 0.)).collect();
    FftPlanner::new().plan_fft_forward(a.len()).process(&mut a);
    Ok(a.into_iter().map(|z| (z.re, z.im)).unzip())
}

#[pyfunction]
fn fft_vec(x: Vec<f64>) -> PyResult<Parts> {
    fft_core(&x)
}

#[pyfunction]
fn fft(x: PyReadonlyArray1<'_, f64>) -> PyResult<Parts> {
    fft_core(x.as_slice()?)
}

#[pyfunction]
fn kernel(kind: &str, m: usize, fs: f64, lo: f64, hi: f64) -> PyResult<Vec<f64>> {
    if kind == "Mentah" {
        return Ok(vec![1.]);
    }
    if m < 3 || m % 2 == 0 {
        return Err(PyValueError::new_err("Gunakan panjang ganjil minimal 3."));
    }
    if kind == "Bandstop" && !(lo > 0. && hi > lo && hi < fs / 2.) {
        return Err(PyValueError::new_err("Periksa frekuensi batas bandstop."));
    }
    let r = (m / 2) as f64;
    let mut h = Vec::with_capacity(m);
    for j in 0..m {
        let t = j as f64 - r;
        let w = match kind {
            "MA" => 1.,
            "SG" => 3. * r * r + 3. * r - 1. - 5. * t * t,
            "Bandstop" => {
                let delta = if t == 0. { 1. } else { 0. };
                let low = |fc: f64| {
                    if t == 0. {
                        2. * fc / fs
                    } else {
                        (TAU * fc * t / fs).sin() / (PI * t)
                    }
                };
                let ham = 0.54 - 0.46 * (TAU * j as f64 / (m - 1) as f64).cos();
                (delta - low(hi) + low(lo)) * ham
            }
            _ => return Err(PyValueError::new_err("Jenis filter tidak dikenal.")),
        };
        h.push(w);
    }
    let dc: f64 = h.iter().sum();
    if dc.abs() < 1e-13 {
        return Err(PyValueError::new_err("Gain DC terlalu kecil."));
    }
    Ok(h.into_iter().map(|v| v / dc).collect())
}

#[pyfunction]
fn centered(x: PyReadonlyArray1<'_, f64>, h: PyReadonlyArray1<'_, f64>) -> PyResult<Vec<f64>> {
    let x = x.as_slice()?;
    let h = h.as_slice()?;
    check(x)?;
    check(h)?;
    if h.len() % 2 == 0 || h.len() > x.len() {
        return Err(PyValueError::new_err("Periksa panjang kernel."));
    }
    let r = h.len() / 2;
    let mut y = vec![0.; x.len()];
    for (i, v) in y.iter_mut().enumerate() {
        for (j, w) in h.iter().enumerate() {
            let p = (i + r) as isize - j as isize;
            let k = p.unsigned_abs();
            let k = if k >= x.len() { 2 * x.len() - 2 - k } else { k };
            *v += x[k] * w;
        }
    }
    Ok(y)
}

#[pyfunction]
fn save_csv(path: &str, t: Vec<f64>, x: Vec<f64>, y: Vec<f64>) -> PyResult<()> {
    check(&t)?;
    check(&x)?;
    check(&y)?;
    if t.len() != x.len() || x.len() != y.len() {
        return Err(PyValueError::new_err("Panjang ekspor tidak sama."));
    }
    let mut out = BufWriter::new(File::create(path)?);
    writeln!(out, "menit,asli,filter")?;
    for i in 0..t.len() {
        writeln!(out, "{},{},{}", t[i], x[i], y[i])?;
    }
    out.flush()?;
    Ok(())
}

#[pymodule]
fn sps_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(gabung, m)?)?;
    m.add_function(wrap_pyfunction!(conv_vec, m)?)?;
    m.add_function(wrap_pyfunction!(convolve, m)?)?;
    m.add_function(wrap_pyfunction!(transform, m)?)?;
    m.add_function(wrap_pyfunction!(fft_vec, m)?)?;
    m.add_function(wrap_pyfunction!(fft, m)?)?;
    m.add_function(wrap_pyfunction!(kernel, m)?)?;
    m.add_function(wrap_pyfunction!(centered, m)?)?;
    m.add_function(wrap_pyfunction!(save_csv, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn impulse() {
        assert_eq!(linear(&[2., -1., 4.], &[1.]), [2., -1., 4.]);
    }
    #[test]
    fn manual() {
        assert_eq!(linear(&[1., 2., 3.], &[1., -1., 2.]), [1., 1., 3., 1., 6.]);
    }
    #[test]
    fn commutes() {
        let x = [1., 2., 3.];
        let h = [0., 2., -1.];
        assert_eq!(linear(&x, &h), linear(&h, &x));
    }
    #[test]
    fn gain() {
        let y = linear(&[4.; 8], &[0.25, 0.5, 0.25]);
        assert_eq!(&y[2..8], &[4.; 6]);
    }
    #[test]
    fn dft4() {
        let a = transform(vec![1., 0., -1., 0.], vec![0.; 4], false).unwrap();
        assert!((a.0[1] - 2.).abs() < 1e-12);
    }
    #[test]
    fn bandstop_dc() {
        let h = kernel("Bandstop", 51, 1., 0.1, 0.2).unwrap();
        assert!((h.iter().sum::<f64>() - 1.).abs() < 1e-12);
    }
}
