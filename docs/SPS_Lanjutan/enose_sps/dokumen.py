"""Tata letak laporan Word A4. Semua tabel dan teks dapat disunting."""

import json
import pandas as pd
from PIL import Image
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE

NAMA = "Muhammad Afin Nur Hilal"
NRP = "2042251110"
M1 = "Radhy, A. (2026). Sistem Pengolahan Sinyal. Kombinasi sinyal, konvolusi, dan DFT. Teknik Instrumentasi, ITS."
M2 = "Radhy, A. Pengolahan Sinyal Electronic Nose. Konvolusi, DFT, dan Filter Digital Lanjut dengan Python, Rust, dan Qt. Modul ajar lanjutan SPS, Teknik Instrumentasi, ITS."
D2 = "Wijaya, D. R., Sarno, R., Zulaika, E., dan Afianti, F. (2022). Electronic nose homogeneous data sets for beef quality classification and microbial population prediction. BMC Research Notes, 15, 237. DOI 10.1186/s13104-022-06126-9."
INK = "183448"
TEAL = "006D66"
ABU = "496171"


def fmt(v, k=2):
    return f"{v:,.{k}f}".translate(str.maketrans(",.", ".,"))


def baca(p, nama):
    return pd.read_csv(p / (nama + ".csv"))


def angka(p, nama="angka"):
    return json.loads((p / (nama + ".json")).read_text(encoding="utf8"))


def font(x, nama, ukuran, warna, tebal=False):
    x.font.name = nama
    x.font.size = Pt(ukuran)
    x.font.bold = tebal
    x.font.color.rgb = RGBColor.from_string(warna)
    f = x._element.get_or_add_rPr().rFonts
    for key in ["asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"]:
        f.attrib.pop(qn("w:" + key), None)


def prop(tag, **attrs):
    el = OxmlElement("w:" + tag)
    for k, v in attrs.items():
        el.set(qn("w:" + k), str(v))
    return el


class Laporan:
    def __init__(self, jenis, judul):
        self.doc = d = Document()
        d.core_properties.author = NAMA
        d.core_properties.title = judul
        d.core_properties.subject = jenis
        d.core_properties.comments = ""
        s = d.sections[0]
        s.page_width = Cm(21)
        s.page_height = Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.1)
        s.top_margin = Cm(2.15)
        s.bottom_margin = Cm(2.1)
        s.header_distance = s.footer_distance = Cm(1.12)
        for nama, f, uk, w, b, awal, akhir, jarak in [
            ("Normal", "Times New Roman", 12, "17252F", False, 0, 6, 1.14),
            ("Heading 1", "Arial", 18, INK, True, 0, 10, 1.06),
            ("Heading 2", "Arial", 13, TEAL, True, 8, 4, 1.05),
            ("Kecil", "Arial", 9.5, ABU, False, 0, 6, 1.09),
            ("Rumus", "Cambria Math", 12, INK, False, 1, 7, 1.1),
            ("Tanda", "Arial", 9, TEAL, True, 0, 5, 1.05),
            ("Sorot", "Times New Roman", 13, INK, True, 4, 8, 1.12),
        ]:
            st = (
                d.styles[nama]
                if nama in d.styles
                else d.styles.add_style(nama, WD_STYLE_TYPE.PARAGRAPH)
            )
            font(st, f, uk, w, b)
            pf = st.paragraph_format
            pf.space_before = Pt(awal)
            pf.space_after = Pt(akhir)
            pf.line_spacing = jarak
        h = s.header.paragraphs[0]
        h.style = "Kecil"
        font(
            h.add_run("SISTEM PENGOLAHAN SINYAL     /     " + jenis.upper()),
            "Arial",
            9,
            TEAL,
            True,
        )
        h._p.get_or_add_pPr().append(prop("pBdr"))
        h._p.pPr.find(qn("w:pBdr")).append(
            prop("bottom", val="single", sz=6, space=5, color="A1C7C2")
        )
        f = s.footer.paragraphs[0]
        f.style = "Kecil"
        f.paragraph_format.tab_stops.add_tab_stop(Cm(15.5))
        f.add_run(NAMA + "    /    " + NRP + "\t")
        f._p.append(prop("fldSimple", instr="PAGE"))
        self.p("TUGAS INDIVIDU     /     TEKNIK INSTRUMENTASI     /     2026", "Tanda")
        self.p(judul, "Heading 1")
        self.p(
            NAMA
            + "    •    NRP "
            + NRP
            + "\nDepartemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember\nMata kuliah Sistem Pengolahan Sinyal    •    Ahmad Radhy, S.Si., M.Si.",
            "Kecil",
        )
        self.no = 0

    def p(self, t, style="Normal"):
        q = self.doc.add_paragraph(str(t), style)
        if style == "Normal":
            q.alignment = Align.JUSTIFY
        return q

    def page(self, bagian, judul):
        q = self.p(bagian.upper(), "Tanda")
        q.paragraph_format.page_break_before = True
        self.p(judul, "Heading 1")

    def h(self, t):
        self.p(t, "Heading 2")

    def eq(self, t):
        self.p(t, "Rumus").alignment = Align.CENTER

    def note(self, t):
        self.p(t, "Kecil")

    def lead(self, t):
        self.p(t, "Sorot")

    def fig(self, path, teks, lebar=16.4, tinggi=9):
        with Image.open(path) as im:
            w = min(lebar, tinggi * im.width / im.height)
        q = self.p("")
        q.alignment = Align.CENTER
        q.paragraph_format.space_after = Pt(2)
        q.paragraph_format.keep_with_next = True
        pic = q.add_run().add_picture(str(path), width=Cm(w))
        pic._inline.docPr.set("descr", teks)
        self.no += 1
        self.note("Gambar " + str(self.no) + ". " + teks)

    def table(self, header, rows, widths=None, uk=10.1, left=(0,)):
        data = [header, *list(rows)]
        n = len(header)
        widths = widths or [1] * n
        t = self.doc.add_table(rows=0, cols=n)
        t.autofit = False
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, w in enumerate(widths):
            t.columns[j].width = Cm(16.76 * w / sum(widths))
        for i, row in enumerate(data):
            assert len(row) == n
            r = t.add_row()
            r._tr.get_or_add_trPr().append(prop("cantSplit"))
            if not i:
                r._tr.get_or_add_trPr().append(prop("tblHeader"))
            for j, (c, val) in enumerate(zip(r.cells, row)):
                c.width = t.columns[j].width
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                c._tc.get_or_add_tcPr().append(
                    prop(
                        "shd", fill=INK if i == 0 else ("EDF4F4" if i % 2 else "F8FAFA")
                    )
                )
                q = c.paragraphs[0]
                q.alignment = Align.LEFT if j in left else Align.RIGHT
                pf = q.paragraph_format
                pf.space_before = Pt(3.8)
                pf.space_after = Pt(3.8)
                pf.line_spacing = 1.03
                font(
                    q.add_run(str(val)),
                    "Arial",
                    uk if i else uk - 0.4,
                    INK if i else "FFFFFF",
                    not i,
                )
        q = self.p("", "Kecil")
        q.paragraph_format.line_spacing = Pt(2)
        q.paragraph_format.space_after = Pt(3)

    def save(self, path):
        path.parent.mkdir(exist_ok=True, parents=True)
        self.doc.save(path)
