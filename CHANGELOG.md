# Changelog

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/) dan versi semantik.

## [1.1.0] - 2026-12-02
### Ditambahkan
- `tests/test_skills.py`: 14 uji otomatis (format DOCX, pemeriksa, audit klaim, cermin dan arsip).
- `build.ps1`: membuat `.agents/skills` dan `dist/*.skill` dari `skills/`; `-Check` untuk CI.
- Installer: konfirmasi sebelum menimpa, opsi `-Force` dan `-Only`, dukungan Codex.
- Lisensi per skill di manifest plugin.

### Diperbaiki
- Arsip `dist/*.skill` memakai backslash di nama entri; kini memakai garis miring.

## [1.0.0]
- Rilis awal: `panduan-kti-unila` dan `riset-dan-sidang-ilmiah`.
