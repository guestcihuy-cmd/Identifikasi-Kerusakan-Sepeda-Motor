"""Fitur penjelasan (explanation facility): alasan di balik kesimpulan."""
from __future__ import annotations

from .knowledge_loader import BasisPengetahuan


def format_cf(nilai: float, desimal: int = 2) -> str:
    """Format angka ala Indonesia (koma desimal)."""
    return f"{nilai:.{desimal}f}".replace(".", ",")


def susun_penjelasan(kb: BasisPengetahuan, fakta: list, hasil: list) -> str:
    baris = [f"Jenis motor : {kb.meta['nama']}", "", "Fakta (gejala dipilih):"]
    baris += [f"  - {k}: {kb.gejala_by_kode[k]['deskripsi']}" for k in fakta] or ["  (tidak ada)"]

    if not hasil:
        baris += ["", "Tidak ada aturan yang cocok dengan gejala tersebut.",
                  "Pilih minimal satu gejala yang benar-benar dialami motor."]
        return "\n".join(baris)

    utama = hasil[0]
    k = utama.kerusakan
    baris += ["", f"DIAGNOSA UTAMA : {k['nama']} ({k['kode']})",
              f"Keyakinan      : {format_cf(utama.cf)} - {utama.tingkat}",
              f"Sistem terkait : {k['subsistem']}",
              f"Urgensi        : {k['urgensi']}",
              f"Estimasi biaya : {k['biaya']}",
              f"Ciri umum      : {k['ciri_umum']}",
              f"{kb.meta['label_solusi']} : {k['solusi']}",
              "", f"Aturan aktif (fired rules) untuk {k['kode']}:"]
    for a in utama.aturan_aktif:
        baris.append(
            f"  {a.id_aturan}: JIKA {a.kode_gejala} MAKA {k['kode']} | "
            f"CF pakar {format_cf(a.cf_pakar)} x CF user {format_cf(a.cf_user)} "
            f"= {format_cf(a.cf_tunggal, 3)} -> CF kombinasi {format_cf(a.cf_kombinasi, 3)}")

    if len(hasil) > 1:
        baris += ["", "Kemungkinan lain:"]
        for h in hasil[1:]:
            baris.append(f"  - {h.kerusakan['nama']} ({h.kerusakan['kode']}): CF {format_cf(h.cf)}, "
                         f"{h.tingkat}, aturan aktif {len(h.aturan_aktif)}/{h.total_aturan}")

    baris += ["", "Catatan: hasil hanya perkiraan awal (edukatif). Pemeriksaan akhir tetap oleh mekanik."]
    return "\n".join(baris)
