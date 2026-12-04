"""Antarmuka CLI sistem pakar diagnosa kerusakan motor.

Mode interaktif : python -m app.main
Mode langsung   : python -m app.main --jenis injeksi --gejala G08,G11
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Agar bisa dijalankan juga lewat `python app/main.py` dari folder proyek.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.explanation import susun_penjelasan                  # noqa: E402
from engine.inference_engine import MesinInferensi               # noqa: E402
from engine.knowledge_loader import (BasisPengetahuan, KnowledgeBaseError,  # noqa: E402
                                     daftar_jenis, muat_basis)


def pilih_jenis(jenis: list) -> str | None:
    """Menampilkan menu jenis motor. Mengembalikan id jenis, atau None untuk keluar."""
    print("\n=== PILIH JENIS MOTOR ===")
    for no, (_, nama) in enumerate(jenis, start=1):
        print(f"  {no}. {nama}")
    print("  0. Keluar")
    while True:
        isi = input("Pilihan: ").strip()
        if isi == "0":
            return None
        if isi.isdigit() and 1 <= int(isi) <= len(jenis):
            return jenis[int(isi) - 1][0]
        print(f"Pilihan tidak valid. Masukkan angka 0 sampai {len(jenis)}.")


def tampilkan_gejala(kb: BasisPengetahuan) -> None:
    print(f"\n=== GEJALA: {kb.meta['nama']} ===")
    kategori_terakhir = None
    for no, g in enumerate(kb.gejala, start=1):
        if g["kategori"] != kategori_terakhir:
            kategori_terakhir = g["kategori"]
            print(f"\n[{kategori_terakhir}]")
        print(f"  {no:>2}. ({g['kode']}) {g['deskripsi']}")


def urai_pilihan(teks: str, kb: BasisPengetahuan) -> list:
    """Mengubah '1, 3 G05' menjadi daftar kode gejala. Melempar ValueError bila ada yang salah."""
    kode = []
    for token in re.split(r"[,\s]+", teks.strip()):
        if token.isdigit():
            if not 1 <= int(token) <= len(kb.gejala):
                raise ValueError(f"Nomor {token} di luar daftar (1-{len(kb.gejala)}).")
            kode.append(kb.gejala[int(token) - 1]["kode"])
        elif token.upper() in kb.gejala_by_kode:
            kode.append(token.upper())
        else:
            raise ValueError(f"'{token}' bukan nomor atau kode gejala yang valid.")
    return list(dict.fromkeys(kode))


def baca_gejala(kb: BasisPengetahuan) -> list:
    while True:
        teks = input("\nMasukkan nomor/kode gejala (pisahkan koma), Enter untuk batal: ").strip()
        if not teks:
            return []
        try:
            return urai_pilihan(teks, kb)
        except ValueError as err:
            print(f"Input tidak valid: {err}")


def tampilkan_hasil(kb: BasisPengetahuan, gejala: list) -> None:
    hasil = MesinInferensi(kb).diagnosa(gejala)
    print("\n" + "=" * 70 + "\n" + susun_penjelasan(kb, gejala, hasil) + "\n" + "=" * 70)


def jalankan_interaktif() -> None:
    jenis = daftar_jenis()
    while True:
        jenis_id = pilih_jenis(jenis)
        if jenis_id is None:
            print("Terima kasih.")
            return
        kb = muat_basis(jenis_id)
        tampilkan_gejala(kb)
        gejala = baca_gejala(kb)
        if gejala:
            tampilkan_hasil(kb, gejala)
        else:
            print("Tidak ada gejala dipilih, diagnosa dibatalkan.")
        if input("\nDiagnosa lagi? (y/n): ").strip().lower() != "y":
            print("Terima kasih.")
            return


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):          # agar tanda kutip tampil benar di Windows
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Sistem pakar diagnosa kerusakan motor")
    parser.add_argument("--jenis", help="id jenis motor: karburator / injeksi / bebek_tanpa_kopling / kopling_manual")
    parser.add_argument("--gejala", help="kode gejala dipisah koma, mis. G08,G11")
    args = parser.parse_args(argv)

    try:
        if args.jenis:                                # mode langsung (untuk demo/uji)
            kb = muat_basis(args.jenis)
            gejala = urai_pilihan(args.gejala, kb) if args.gejala else []
            tampilkan_hasil(kb, gejala)
        else:
            jalankan_interaktif()
        return 0
    except (KnowledgeBaseError, ValueError) as err:
        print(f"Galat: {err}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
