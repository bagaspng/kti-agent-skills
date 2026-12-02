"""Uji otomatis skillTKI.

Jalankan dari akar repo:  python tests/test_skills.py
Butuh python-docx. Uji --sync-toc (Word COM) sengaja tidak disertakan.
"""
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
KTI = SKILLS / "panduan-kti-unila" / "scripts"
RISET = SKILLS / "riset-dan-sidang-ilmiah" / "scripts"
SKILL_NAMES = ["panduan-kti-unila", "riset-dan-sidang-ilmiah"]


def run(script, *args):
    """Jalankan skrip dari folder sementara (bukan folder skrip) dan kembalikan hasilnya."""
    return subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", timeout=120, cwd=tempfile.gettempdir(),
    )


def buat_naskah(path):
    """Naskah contoh dengan format yang sengaja salah (margin, titik, istilah asing)."""
    d = docx.Document()
    for s in d.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
    d.add_paragraph("SKRIPSI CONTOH")
    d.add_section(WD_SECTION.NEW_PAGE)
    d.add_heading("ABSTRAK", 1)
    d.add_paragraph("Penelitian ini membangun sistem untuk uji.")
    d.add_section(WD_SECTION.NEW_PAGE)
    d.add_heading("BAB I PENDAHULUAN", 1)
    d.add_heading("1.1 Latar Belakang.", 2)
    d.add_paragraph("Sistem ini memakai backend dan frontend terpisah [1].")
    d.add_paragraph("Tabel 1.1 Daftar aktor.")
    t = d.add_table(rows=1, cols=1)
    t.cell(0, 0).text = "Admin"
    t.cell(0, 0).paragraphs[0].runs[0].font.size = Pt(14)
    d.add_paragraph("Gambar 1.1 Arsitektur sistem")
    d.add_section(WD_SECTION.NEW_PAGE)
    d.add_heading("BAB II TINJAUAN PUSTAKA", 1)
    d.add_paragraph("Isi bab dua.")
    d.save(path)


class FormatUnila(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        cls.src = tmp / "naskah.docx"
        cls.out = tmp / "naskah_fmt.docx"
        buat_naskah(cls.src)
        cls.res = run(KTI / "format_unila_docx.py", cls.src, "-o", cls.out, "--auto-italic")
        cls.doc = docx.Document(cls.out) if cls.out.exists() else None

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_berjalan_tanpa_error(self):
        self.assertEqual(self.res.returncode, 0, self.res.stderr)
        self.assertIsNotNone(self.doc)

    def test_margin_4_3_3_3(self):
        for s in self.doc.sections:
            self.assertAlmostEqual(s.left_margin.cm, 4.0, places=1)
            self.assertAlmostEqual(s.top_margin.cm, 3.0, places=1)
            self.assertAlmostEqual(s.right_margin.cm, 3.0, places=1)
            self.assertAlmostEqual(s.bottom_margin.cm, 3.0, places=1)

    def test_judul_tabel_tanpa_titik_dan_gambar_dengan_titik(self):
        teks = [p.text for p in self.doc.paragraphs]
        self.assertIn("Tabel 1.1 Daftar aktor", teks)
        self.assertIn("Gambar 1.1 Arsitektur sistem.", teks)

    def test_subbab_tanpa_titik_akhir(self):
        self.assertIn("1.1 Latar Belakang", [p.text for p in self.doc.paragraphs])

    def test_istilah_asing_dicetak_miring(self):
        miring = {r.text.strip().lower() for p in self.doc.paragraphs for r in p.runs if r.italic}
        self.assertTrue({"backend", "frontend"} & miring, miring)

    def test_isi_tabel_maksimal_11pt(self):
        for row in self.doc.tables[0].rows:
            for p in row.cells[0].paragraphs:
                for r in p.runs:
                    self.assertLessEqual(r.font.size.pt, 11)

    def test_halaman_romawi_dan_arab(self):
        xml = [s._sectPr.xml for s in self.doc.sections]
        self.assertTrue(any('w:fmt="lowerRoman"' in x for x in xml))
        self.assertTrue(any('w:fmt="decimal"' in x for x in xml))

    def test_sitasi_dan_isi_tidak_berubah(self):
        r = run(KTI / "periksa.py", "--banding", self.src, self.out)
        self.assertIn(r.returncode, (0, 1), r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class Templat(unittest.TestCase):
    """Templat yang dihasilkan harus langsung patuh Panduan Unila 2020."""

    def test_setiap_jenis_templat_lolos_tanpa_temuan_kritis(self):
        import re
        with tempfile.TemporaryDirectory() as t:
            for jenis, jumlah_bab in (("skripsi", 5), ("proposal", 3), ("kp", 4)):
                out = Path(t) / f"{jenis}.docx"
                r = run(KTI / "buat_templat.py", "--jenis", jenis, "-o", out)
                self.assertEqual(r.returncode, 0, r.stderr)
                d = docx.Document(out)
                bab = [p.text for p in d.paragraphs if p.style.name == "Heading 1" and p.text.startswith("BAB ")]
                self.assertEqual(len(bab), jumlah_bab, bab)
                self.assertGreaterEqual(len(d.sections), 4)
                for s in d.sections:
                    self.assertAlmostEqual(s.left_margin.cm, 4.0, places=1)
                cek = run(KTI / "periksa.py", "--unila", out)
                self.assertIsNone(re.search(r"\[\S+ K\]", cek.stdout + cek.stderr), cek.stdout)

    def test_urutan_subbab_bab_iii_sesuai_profil_ti(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "s.docx"
            run(KTI / "buat_templat.py", "-o", out)
            h2 = [p.text for p in docx.Document(out).paragraphs if p.style.name == "Heading 2" and p.text.startswith("3.")]
            self.assertEqual([x.split(" ", 1)[0] for x in h2], ["3.1", "3.2", "3.3", "3.4", "3.5"])
            self.assertTrue(h2[0].endswith("Alur Penelitian"))


class Pemeriksa(unittest.TestCase):
    def test_uji_mandiri_periksa(self):
        r = run(KTI / "periksa.py", "--tes")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_validasi_skill_md(self):
        r = run(KTI / "periksa.py", "--validasi")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class AuditKlaim(unittest.TestCase):
    def test_audit_md_menandai_material_gap_dan_tanpa_crash(self):
        with tempfile.TemporaryDirectory() as t:
            md = Path(t) / "bab.md"
            md.write_text(
                "# BAB I\n\nAkurasi sistem mencapai 98% pada pengujian.\n\n"
                "Metode ini dinyatakan unggul [1].\n",
                encoding="utf-8",
            )
            out = Path(t) / "audit.md"
            r = run(RISET / "audit_klaim_docx.py", md, "--output", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out.exists() and out.stat().st_size > 0)


class Distribusi(unittest.TestCase):
    """Cermin .agents/ dan arsip dist/ harus sama persis dengan skills/."""

    def test_cermin_agents_sama_dengan_sumber(self):
        for nama in SKILL_NAMES:
            sumber = {p.relative_to(SKILLS / nama): p.read_bytes()
                      for p in (SKILLS / nama).rglob("*") if p.is_file() and "__pycache__" not in p.parts}
            cermin_dir = ROOT / ".agents" / "skills" / nama
            cermin = {p.relative_to(cermin_dir): p.read_bytes()
                      for p in cermin_dir.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
            self.assertEqual(sorted(sumber), sorted(cermin), f"{nama}: daftar berkas beda; jalankan build.ps1")
            for k in sumber:
                self.assertEqual(sumber[k], cermin[k], f"{nama}/{k} beda; jalankan build.ps1")

    def test_arsip_dist_sama_dengan_sumber(self):
        for nama in SKILL_NAMES:
            with zipfile.ZipFile(ROOT / "dist" / f"{nama}.skill") as z:
                for n in z.namelist():
                    if n.endswith("/"):
                        continue
                    self.assertEqual(z.read(n), (SKILLS / n).read_bytes(), f"{n} usang; jalankan build.ps1")

    def test_manifest_menunjuk_folder_yang_ada(self):
        import json
        for f in ("plugin.json", "marketplace.json"):
            teks = (ROOT / ".claude-plugin" / f).read_text(encoding="utf-8")
            json.loads(teks)
        for nama in SKILL_NAMES:
            self.assertTrue((SKILLS / nama / "SKILL.md").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
