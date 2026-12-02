#!/usr/bin/env python3
"""Buat templat skripsi kosong sesuai Panduan KTI Unila 2020 dan profil S1 TI FT Unila.

Pemakaian:
    python scripts/buat_templat.py                        # tulis templat_skripsi_unila.docx
    python scripts/buat_templat.py -o skripsi_p1.docx
    python scripts/buat_templat.py --jenis proposal       # hanya Bab I-III
    python scripts/buat_templat.py --jenis kp             # Laporan KP: Bab I-IV

Templat berisi kerangka, bukan isi. Teks petunjuk memakai tanda [ISI: ...] atau
[PERLU DATA: ...] agar mudah dicari dan tidak terbawa ke naskah akhir. Tata letak
(margin 4-3-3-3, Times New Roman 12 pt, tiga zona nomor halaman, aturan titik
judul tabel dan gambar) diterapkan oleh format_unila_docx.py yang sama.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import docx  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt  # noqa: E402

import format_unila_docx as fmt  # noqa: E402

ISI_TEKS = "[ISI: {}]"

# Judul yang dimuat templat; harus sama dengan judul di bab agar --sync-toc bisa mengisi nomor halaman.
DAFTAR_TABEL = [
    "Tabel 2.1 Penelitian terdahulu (literatur nasional)",
    "Tabel 2.2 Penelitian terdahulu (literatur internasional)",
    "Tabel 3.1 Jadwal pelaksanaan penelitian",
    "Tabel 3.2 Perangkat keras dan perangkat lunak penelitian",
]
DAFTAR_GAMBAR = ["Gambar 3.1. Alur penelitian"]


def petunjuk(doc, teks):
    return doc.add_paragraph(ISI_TEKS.format(teks))


def tengah(doc, teks, tebal=True, sebelum=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(sebelum)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(teks)
    r.bold = tebal
    return p


def baris_daftar(doc, kiri, hal="0"):
    """Satu baris daftar tabel/gambar: judul, titik pemandu, nomor halaman."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    p.add_run(f"{kiri}\t{hal}")
    return p


def medan_daftar_isi(doc):
    """Sisipkan bidang TOC Word untuk Daftar Isi; diperbarui oleh --sync-toc."""
    p = doc.add_paragraph()
    r = p.add_run()
    for tipe, isi in (("begin", None), ("instr", 'TOC \\o "1-3" \\h \\z \\u'), ("separate", None)):
        if tipe == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = isi
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tipe)
        r._r.append(el)
    p.add_run("[Perbarui bidang ini di Word: klik kanan, Update Field; atau jalankan format_unila_docx.py --sync-toc]")
    r2 = p.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r2._r.append(end)


def bagian_baru(doc):
    return doc.add_section(WD_SECTION.NEW_PAGE)


def sampul(doc, jenis):
    nama = {"skripsi": "SKRIPSI", "proposal": "PROPOSAL SKRIPSI", "kp": "LAPORAN KERJA PRAKTIK"}[jenis]
    tengah(doc, nama)
    tengah(doc, "[ISI: JUDUL DALAM HURUF KAPITAL, MAKSIMAL 3 BARIS]", sebelum=36)
    tengah(doc, "Oleh", tebal=False, sebelum=60)
    tengah(doc, "[ISI: NAMA LENGKAP]")
    tengah(doc, "NPM [ISI: NPM]")
    tengah(doc, "[ISI: logo Universitas Lampung, tinggi sekitar 4 cm]", tebal=False, sebelum=60)
    tengah(doc, "PROGRAM STUDI TEKNIK INFORMATIKA", sebelum=60)
    tengah(doc, "FAKULTAS TEKNIK")
    tengah(doc, "UNIVERSITAS LAMPUNG")
    tengah(doc, "BANDAR LAMPUNG")
    tengah(doc, "[ISI: TAHUN]")
    doc.add_page_break()
    # Halaman judul dalam (isi sama dengan sampul, ditambah pernyataan pengajuan)
    tengah(doc, "[ISI: JUDUL DALAM HURUF KAPITAL]")
    tengah(doc, "Oleh", tebal=False, sebelum=36)
    tengah(doc, "[ISI: NAMA LENGKAP]")
    tengah(doc, "NPM [ISI: NPM]")
    p = doc.add_paragraph("[ISI: pernyataan pengajuan. Contoh: Skripsi sebagai salah satu syarat untuk mencapai gelar SARJANA KOMPUTER. "
                          "Program Studi Teknik Informatika, Fakultas Teknik, Universitas Lampung.]")
    p.paragraph_format.space_before = Pt(36)
    tengah(doc, "PROGRAM STUDI TEKNIK INFORMATIKA", sebelum=48)
    tengah(doc, "FAKULTAS TEKNIK")
    tengah(doc, "UNIVERSITAS LAMPUNG")
    tengah(doc, "BANDAR LAMPUNG")
    tengah(doc, "[ISI: TAHUN]")
    doc.add_page_break()
    # Lembar persetujuan, pengesahan, dan pernyataan
    for judul in ("LEMBAR PERSETUJUAN", "LEMBAR PENGESAHAN", "PERNYATAAN KEASLIAN KARYA"):
        tengah(doc, judul)
        petunjuk(doc, "isi sesuai formulir resmi program studi; tanda tangan dan nama dosen dari bukti persetujuan nyata, "
                      "jangan diisi sebelum ada pengesahan")
        doc.add_page_break()


def awal(doc):
    for judul, teks in (
        ("ABSTRAK", "150-250 kata: masalah, tujuan, metode, hasil utama dengan angka, lalu simpulan. "
                    "Tanpa sitasi. Tutup dengan 3-5 kata kunci."),
        ("ABSTRACT", "terjemahan setara dari Abstrak. Angka desimal memakai titik, bukan koma."),
        ("PRAKATA", "ucapan terima kasih; jika AI dipakai, cantumkan pernyataan penggunaan (lihat KONTRAK.md)."),
    ):
        doc.add_heading(judul, 1)
        petunjuk(doc, teks)
        doc.add_page_break()
    doc.add_heading("DAFTAR ISI", 1)
    medan_daftar_isi(doc)
    doc.add_page_break()
    doc.add_heading("DAFTAR TABEL", 1)
    for x in DAFTAR_TABEL:
        baris_daftar(doc, x)
    doc.add_page_break()
    doc.add_heading("DAFTAR GAMBAR", 1)
    for x in DAFTAR_GAMBAR:
        baris_daftar(doc, x)
    doc.add_page_break()
    doc.add_heading("DAFTAR LAMPIRAN", 1)
    baris_daftar(doc, "Lampiran 1 [ISI: judul lampiran]")


def bab1(doc):
    doc.add_heading("BAB I PENDAHULUAN", 1)
    for n, j, t in (
        ("1.1", "Latar Belakang", "konteks, kondisi di lapangan, masalah, celah penelitian terdahulu, solusi yang diusulkan"),
        ("1.2", "Rumusan Masalah", "kalimat tanya terukur untuk perancangan atau implementasi dan untuk pengujian"),
        ("1.3", "Tujuan", "satu tujuan untuk satu rumusan masalah, dalam kalimat pernyataan"),
        ("1.4", "Batasan Masalah", "lingkup sistem, jumlah aktor, jenis pengujian, lingkungan penerapan"),
        ("1.5", "Manfaat", "manfaat praktis dan manfaat akademis"),
        ("1.6", "Sistematika Penulisan", "ringkasan isi Bab I sampai Bab V"),
    ):
        doc.add_heading(f"{n} {j}", 2)
        petunjuk(doc, t)


def bab2(doc):
    doc.add_heading("BAB II TINJAUAN PUSTAKA", 1)
    doc.add_heading("2.1 Landasan Teori", 2)
    petunjuk(doc, "mengalir dari domain masalah ke arsitektur, teknologi inti, metode pengembangan, pemodelan, dan pengujian; "
                  "setiap pilihan teknologi disertai pembanding dari literatur [n]")
    doc.add_heading("2.2 Penelitian Terdahulu", 2)
    for judul in DAFTAR_TABEL[:2]:
        doc.add_paragraph(judul)
        t = doc.add_table(rows=2, cols=5)
        t.style = "Table Grid"
        for i, h in enumerate(("No", "Penulis dan Tahun", "Masalah", "Metode", "Hasil dan Keterbatasan")):
            t.cell(0, i).text = h
        for c in t.rows[1].cells:
            c.text = "[PERLU RUJUKAN: dari sumber terverifikasi]"
        doc.add_paragraph()
    petunjuk(doc, "narasi persamaan, keterbatasan, dan posisi kebaruan penelitian ini")


def bab3(doc):
    doc.add_heading("BAB III METODOLOGI PENELITIAN", 1)
    doc.add_heading("3.1 Alur Penelitian", 2)
    petunjuk(doc, "diagram alur 7 tahap, label berbahasa Indonesia")
    doc.add_paragraph(DAFTAR_GAMBAR[0]).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading("3.2 Waktu dan Tempat Penelitian", 2)
    petunjuk(doc, "rentang bulan dan lokasi; harus sama dengan jadwal dan dengan naskah pasangan (BE atau FE)")
    doc.add_paragraph(DAFTAR_TABEL[2])
    t = doc.add_table(rows=2, cols=3)
    t.style = "Table Grid"
    for i, h in enumerate(("Kegiatan", "Bulan", "Keterangan")):
        t.cell(0, i).text = h
    t.cell(1, 0).text = "[PERLU DATA: kegiatan]"
    doc.add_paragraph()
    doc.add_heading("3.3 Bahan dan Alat", 2)
    doc.add_heading("3.3.1 Bahan Penelitian", 3)
    petunjuk(doc, "data primer dan sekunder")
    doc.add_heading("3.3.2 Alat Penelitian", 3)
    doc.add_paragraph(DAFTAR_TABEL[3])
    t = doc.add_table(rows=2, cols=3)
    t.style = "Table Grid"
    for i, h in enumerate(("Jenis", "Nama", "Spesifikasi")):
        t.cell(0, i).text = h
    t.cell(1, 0).text = "[PERLU DATA: perangkat]"
    doc.add_paragraph()
    doc.add_heading("3.4 Metode Penelitian", 2)
    petunjuk(doc, "kerangka kerja pengembangan yang dipakai (misalnya Scrum) beserta strukturnya")
    for n, j in (("3.4.1", "Analisis Kebutuhan"), ("3.4.2", "Perancangan Sistem"), ("3.4.3", "Pelaksanaan Sprint")):
        doc.add_heading(f"{n} {j}", 3)
        petunjuk(doc, j.lower())
    doc.add_heading("3.5 Metode Pengujian", 2)
    petunjuk(doc, "pengujian fungsional, keamanan, dan kinerja yang dipilih beserta alasannya")


def bab4(doc):
    doc.add_heading("BAB IV HASIL DAN PEMBAHASAN", 1)
    for n, j, t in (
        ("4.1", "Hasil Implementasi", "ERD, diagram aktivitas, dan diagram urutan; label diagram berbahasa Indonesia"),
        ("4.2", "Hasil Pengujian", "hanya hasil yang benar-benar diukur; angka dari pengguna, bukan perkiraan"),
        ("4.3", "Pembahasan", "tafsirkan hasil, bandingkan dengan literatur [n], tulis keterbatasan secara jujur"),
    ):
        doc.add_heading(f"{n} {j}", 2)
        petunjuk(doc, t)


def bab5(doc):
    doc.add_heading("BAB V SIMPULAN DAN SARAN", 1)
    doc.add_heading("5.1 Simpulan", 2)
    petunjuk(doc, "jawab rumusan masalah satu per satu dengan angka utama; tanpa temuan baru")
    doc.add_heading("5.2 Saran", 2)
    petunjuk(doc, "saran yang bisa dikerjakan dan berasal dari temuan atau keterbatasan")


def pustaka(doc):
    doc.add_heading("DAFTAR PUSTAKA", 1)
    petunjuk(doc, "gaya IEEE, urut kemunculan; setiap entri harus terverifikasi, gunakan openalex.py rujukan <DOI> --gaya ieee")
    doc.add_paragraph("[n] [PERLU RUJUKAN: tulis entri bernomor [1], [2], dst. setelah rujukan terverifikasi]")


def lampiran(doc):
    doc.add_heading("LAMPIRAN", 1)
    petunjuk(doc, "kode sumber, data pendukung, surat izin, dan dokumentasi")


BAB = {"bab1": bab1, "bab2": bab2, "bab3": bab3, "bab4": bab4, "bab5": bab5}

JENIS = {
    "skripsi": ("bab1", "bab2", "bab3", "bab4", "bab5"),
    "proposal": ("bab1", "bab2", "bab3"),
    "kp": ("bab1", "bab2", "bab3", "bab4"),
}


def bangun(jenis, keluar):
    doc = docx.Document()
    sampul(doc, jenis)
    awal(doc)
    for nama in JENIS[jenis]:
        bagian_baru(doc)
        BAB[nama](doc)
    bagian_baru(doc)
    pustaka(doc)
    bagian_baru(doc)
    lampiran(doc)
    tmp = Path(keluar)
    doc.save(tmp)
    fmt.format_unila_document(str(tmp), str(tmp), auto_italic=True)
    return tmp


def main():
    ap = argparse.ArgumentParser(description="Buat templat skripsi Unila kosong")
    ap.add_argument("-o", "--output", default="templat_skripsi_unila.docx")
    ap.add_argument("--jenis", choices=sorted(JENIS), default="skripsi")
    a = ap.parse_args()
    bangun(a.jenis, a.output)
    print(f"[OK] Templat '{a.jenis}' dibuat: {a.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
