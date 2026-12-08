import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

ApplicationWindow {
    id: app
    width: 1290
    height: 820
    minimumWidth: 920
    minimumHeight: 640
    visible: true
    title: "SPS  •  Transisi mutu daging"
    color: "#ffffff"
    property bool evaluasi: tab.currentIndex === 1
    function hitung() {
        if (evaluasi) backend.validation(cut.currentText, modelP1.currentText)
        else backend.process(cut.currentText, kanal.currentText, mesin.currentText,
                             filter.currentText, lebar.value, Number(lo.text.replace(",", ".")), Number(hi.text.replace(",", ".")))
        pending = false
    }
    property bool pending: false
    function ubah() { pending = true }
    Component.onCompleted: hitung()
    FileDialog {
        id: ekspor
        title: "Simpan sinyal terfilter"
        fileMode: FileDialog.SaveFile
        nameFilters: ["CSV (*.csv)"]
        defaultSuffix: "csv"
        onAccepted: backend.saveCsv(selectedFile)
    }
    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 70
            color: "#163448"
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 24
                anchors.rightMargin: 24
                Label { text: "Transisi mutu daging sapi"; color: "white"; font.pixelSize: 24; font.bold: true }
                Item { Layout.fillWidth: true }
                Label { text: "E-nose    /    12 potongan    /    1 sampel per menit"; color: "#dceaf0"; font.pixelSize: 14 }
            }
        }
        RowLayout {
            Layout.fillHeight: true
            Layout.fillWidth: true
            spacing: 0
            Rectangle {
                Layout.preferredWidth: 264
                Layout.fillHeight: true
                color: "#eff4f6"
                ScrollView {
                    anchors.fill: parent
                    anchors.margins: 18
                    contentWidth: availableWidth
                    ColumnLayout {
                        width: parent.width
                        spacing: 10
                        Label { text: "Potongan daging"; font.bold: true }
                        ComboBox { id: cut; objectName: "cut"; Layout.fillWidth: true; model: backend.cuts; onActivated: app.ubah() }
                        Label { text: "Kanal sensor"; visible: !app.evaluasi }
                        ComboBox { id: kanal; objectName: "kanal"; Layout.fillWidth: true; visible: !app.evaluasi; model: backend.channels; onActivated: app.ubah() }
                        Label { text: "Mesin perhitungan"; visible: !app.evaluasi }
                        ComboBox { id: mesin; objectName: "mesin"; Layout.fillWidth: true; visible: !app.evaluasi; model: backend.engines; onActivated: app.ubah() }
                        Label { text: "Filter"; visible: !app.evaluasi }
                        ComboBox { id: filter; objectName: "filter"; Layout.fillWidth: true; visible: !app.evaluasi; model: ["Mentah","MA","SG","Bandstop"]; currentIndex: 1; onActivated: app.ubah() }
                        Label { text: "Panjang filter (ganjil)"; visible: !app.evaluasi && filter.currentIndex > 0 }
                        SpinBox { id: lebar; objectName: "lebar"; from: 3; to: 501; stepSize: 2; value: 21; editable: true; Layout.fillWidth: true; visible: !app.evaluasi && filter.currentIndex > 0; onValueModified: app.ubah() }
                        Label { text: "Pita redam (siklus/menit)"; visible: !app.evaluasi && filter.currentIndex === 3 }
                        RowLayout {
                            visible: !app.evaluasi && filter.currentIndex === 3
                            Layout.fillWidth: true
                            TextField { id: lo; text: "0.08"; Layout.fillWidth: true; Layout.preferredWidth: 70; onTextEdited: app.ubah() }
                            TextField { id: hi; text: "0.16"; Layout.fillWidth: true; Layout.preferredWidth: 70; onTextEdited: app.ubah() }
                        }
                        Label { text: "Metode yang diuji"; visible: app.evaluasi }
                        ComboBox { id: modelP1; objectName: "modelP1"; Layout.fillWidth: true; visible: app.evaluasi; model: ["Mentah","MA5","MA21","MA51","SG21","Jam"]; currentIndex: 2; onActivated: app.ubah() }
                        Button {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 43
                            text: app.evaluasi ? "Tampilkan hasil uji" : "Hitung dan tampilkan"
                            contentItem: Label { text: parent.text; color: "white"; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.bold: true }
                            background: Rectangle { color: parent.down ? "#05584e" : "#007769"; radius: 4 }
                            onClicked: app.hitung()
                        }
                        Button { text: "Ekspor CSV"; visible: !app.evaluasi; enabled: backend.ready && !app.pending; Layout.fillWidth: true; onClicked: ekspor.open() }
                        Label {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: "#465b68"
                            text: app.evaluasi ? "Setiap lipatan menahan satu potongan utuh. Angka ditampilkan dari hasil validasi yang telah dihitung." : "MA merata-ratakan sampel. SG memakai polinom kuadrat. Bandstop meredam pita yang dipilih. Semua filter di sini bekerja terpusat dengan refleksi tepi."
                        }
                    }
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.margins: 16
                spacing: 7
                TabBar {
                    id: tab
                    objectName: "tab"
                    Layout.fillWidth: true
                    TabButton { text: "Sinyal dan spektrum" }
                    TabButton { text: "Validasi P1 per potongan" }
                    onCurrentIndexChanged: if (app.visible) app.hitung()
                }
                Label { Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#164058"; font.bold: true; text: app.pending ? "Parameter berubah. Tekan tombol di kiri untuk memperbarui grafik." : backend.status }
                Image { source: backend.plotUrl; cache: false; fillMode: Image.PreserveAspectFit; Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumHeight: 220 }
                Label { Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#164058"; font.pixelSize: 14; text: backend.timing }
            }
        }
    }
}
