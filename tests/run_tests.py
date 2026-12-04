"""Menjalankan skenario uji dari test_cases.json dan mencetak tabel Markdown.

Pemakaian:
    python tests/run_tests.py                 # semua kasus
    python tests/run_tests.py --id T01,T04    # hanya kasus tertentu
Kode keluar 0 bila semua kasus sesuai, 1 bila ada yang tidak sesuai.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.explanation import format_cf                       # noqa: E402
from engine.inference_engine import MesinInferensi            # noqa: E402
from engine.knowledge_loader import muat_basis                # noqa: E402

BERKAS = Path(__file__).resolve().parent / "test_cases.json"


def jalankan_kasus(kasus: dict) -> tuple:
    """Mengembalikan (kode_hasil, teks_hasil). kode_hasil: kode kerusakan, None, atau INPUT_TIDAK_VALID."""
    kb = muat_basis(kasus["jenis"])
    try:
        hasil = MesinInferensi(kb).diagnosa(kasus["gejala"])
    except ValueError:
        return "INPUT_TIDAK_VALID", "Input ditolak (kode gejala tidak dikenal)"
    if not hasil:
        return None, "Tidak ada diagnosa"
    utama = hasil[0]
    return utama.kerusakan["kode"], f"{utama.kerusakan['kode']} {utama.kerusakan['nama']} (CF {format_cf(utama.cf)})"


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", help="daftar id kasus dipisah koma")
    args = parser.parse_args(argv)

    kasus_semua = json.loads(BERKAS.read_text(encoding="utf-8"))
    dipilih = set(args.id.split(",")) if args.id else None
    print("| ID | Jenis motor | Gejala (input) | Hasil diharapkan | Hasil aplikasi | Status |")
    print("|---|---|---|---|---|---|")
    gagal = 0
    for kasus in kasus_semua:
        if dipilih and kasus["id"] not in dipilih:
            continue
        kode, teks = jalankan_kasus(kasus)
        sesuai = kode == kasus["harapan"]
        gagal += not sesuai
        kb = muat_basis(kasus["jenis"])
        harapan = {None: "Tidak ada diagnosa", "INPUT_TIDAK_VALID": "Input ditolak"}.get(
            kasus["harapan"]) or f"{kasus['harapan']} {kb.kerusakan_by_kode[kasus['harapan']]['nama']}"
        print(f"| {kasus['id']} | {kb.meta['nama']} | {', '.join(kasus['gejala']) or '(kosong)'} "
              f"| {harapan} | {teks} | {'Sesuai' if sesuai else 'TIDAK SESUAI'} |")
    print(f"\nRingkasan: {gagal} kasus tidak sesuai.")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
