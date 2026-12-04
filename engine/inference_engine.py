"""Mesin inferensi: Forward Chaining + Certainty Factor (CF).

Alur penalaran
1. Fakta awal (working memory) = gejala yang dipilih pengguna.
2. Forward chaining: setiap aturan yang premisnya (gejala) ada di fakta "ditembakkan".
3. CF tunggal   = CF pakar x CF user,  dengan CF pakar = MB - MD.
4. CF kombinasi = CF_lama + CF_tunggal x (1 - CF_lama), per kerusakan, menurut urutan aturan.
5. Kerusakan diurutkan dari CF akhir terbesar.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .knowledge_loader import BasisPengetahuan

AMBANG_TINGGI = 0.75   # CF >= 0,75  -> sangat mungkin
AMBANG_SEDANG = 0.40   # CF >= 0,40  -> kemungkinan sedang; di bawahnya rendah


def tingkat_keyakinan(cf: float) -> str:
    if cf >= AMBANG_TINGGI:
        return "Sangat mungkin (tinggi)"
    if cf >= AMBANG_SEDANG:
        return "Kemungkinan sedang"
    if cf > 0:
        return "Kemungkinan rendah"
    return "Tidak terdeteksi"


def gabung_cf(cf_lama: float, cf_baru: float) -> float:
    """Rumus kombinasi CF untuk dua bukti yang mendukung hipotesis yang sama."""
    return cf_lama + cf_baru * (1 - cf_lama)


@dataclass
class AturanAktif:
    """Jejak satu aturan yang ditembakkan (dipakai untuk fitur penjelasan)."""
    id_aturan: str
    kode_gejala: str
    cf_pakar: float
    cf_user: float
    cf_tunggal: float
    cf_kombinasi: float = 0.0


@dataclass
class HasilDiagnosa:
    kerusakan: dict
    cf: float
    aturan_aktif: list = field(default_factory=list)
    total_aturan: int = 0

    @property
    def tingkat(self) -> str:
        return tingkat_keyakinan(self.cf)


class MesinInferensi:
    def __init__(self, kb: BasisPengetahuan):
        self.kb = kb

    def validasi_fakta(self, gejala) -> list:
        """Menolak kode gejala yang tidak dikenal dan membuang duplikat."""
        asing = [g for g in gejala if g not in self.kb.gejala_by_kode]
        if asing:
            raise ValueError(f"Kode gejala tidak dikenal: {', '.join(asing)}")
        return list(dict.fromkeys(gejala))

    def forward_chaining(self, fakta: list) -> list:
        """Mengembalikan [(kode_kerusakan, AturanAktif)] untuk semua aturan yang cocok."""
        memori_kerja = set(fakta)
        aktif = []
        for aturan in self.kb.aturan:
            if aturan["gejala"] in memori_kerja:
                cf_pakar = aturan["mb"] - aturan["md"]
                cf_user = self.kb.gejala_by_kode[aturan["gejala"]]["cf_user"]
                aktif.append((aturan["kerusakan"], AturanAktif(
                    aturan["id"], aturan["gejala"], cf_pakar, cf_user, cf_pakar * cf_user)))
        return aktif

    def diagnosa(self, gejala) -> list:
        """Menghasilkan daftar HasilDiagnosa (CF terbesar lebih dulu).

        Daftar kosong berarti tidak ada aturan yang cocok (termasuk input kosong).
        """
        fakta = self.validasi_fakta(gejala)
        hasil: dict = {}
        for kode_k, aturan in self.forward_chaining(fakta):
            if kode_k not in hasil:
                total = sum(1 for a in self.kb.aturan if a["kerusakan"] == kode_k)
                hasil[kode_k] = HasilDiagnosa(self.kb.kerusakan_by_kode[kode_k], 0.0, [], total)
            h = hasil[kode_k]
            h.cf = aturan.cf_tunggal if not h.aturan_aktif else gabung_cf(h.cf, aturan.cf_tunggal)
            aturan.cf_kombinasi = h.cf
            h.aturan_aktif.append(aturan)
        return sorted(hasil.values(), key=lambda h: h.cf, reverse=True)
