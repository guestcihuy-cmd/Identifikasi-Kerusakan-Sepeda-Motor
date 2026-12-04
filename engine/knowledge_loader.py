"""Memuat dan memvalidasi basis pengetahuan (knowledge base) dari berkas JSON.

Modul ini hanya mengurus DATA. Logika penalaran ada di inference_engine.py.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

KB_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"


class KnowledgeBaseError(Exception):
    """Dilempar bila basis pengetahuan tidak konsisten atau tidak ditemukan."""


@dataclass
class BasisPengetahuan:
    meta: dict
    gejala: list
    kerusakan: list
    aturan: list
    panduan: dict | None = None
    kode_kedipan_mil: dict | None = None
    peringatan: list = field(default_factory=list)

    def __post_init__(self):
        # Indeks kode -> data, agar pencarian cepat dan kode mudah dibaca.
        self.gejala_by_kode = {g["kode"]: g for g in self.gejala}
        self.kerusakan_by_kode = {k["kode"]: k for k in self.kerusakan}


def validasi(kb: BasisPengetahuan) -> tuple[list, list]:
    """Memeriksa konsistensi KB. Mengembalikan (daftar_galat, daftar_peringatan)."""
    galat, peringatan = [], []

    # 1. Kode harus unik.
    for nama, daftar, kunci in (("gejala", kb.gejala, "kode"),
                                ("kerusakan", kb.kerusakan, "kode"),
                                ("aturan", kb.aturan, "id")):
        kode = [x[kunci] for x in daftar]
        ganda = sorted({k for k in kode if kode.count(k) > 1})
        if ganda:
            galat.append(f"Kode {nama} ganda: {ganda}")

    # 2. CF user harus dalam (0, 1].
    for g in kb.gejala:
        if not 0 < g["cf_user"] <= 1:
            galat.append(f"CF user {g['kode']} di luar rentang (0, 1]")

    # 3. Aturan harus merujuk kode yang ada, dan 0 <= MD <= MB <= 1.
    for a in kb.aturan:
        if a["gejala"] not in kb.gejala_by_kode:
            galat.append(f"{a['id']}: gejala {a['gejala']} tidak ada")
        if a["kerusakan"] not in kb.kerusakan_by_kode:
            galat.append(f"{a['id']}: kerusakan {a['kerusakan']} tidak ada")
        if not 0 <= a["md"] <= a["mb"] <= 1:
            galat.append(f"{a['id']}: harus berlaku 0 <= MD <= MB <= 1")

    # 4. Tidak boleh ada pasangan (kerusakan, gejala) yang diulang (duplikasi/konflik).
    pasangan = [(a["kerusakan"], a["gejala"]) for a in kb.aturan]
    for p in sorted({p for p in pasangan if pasangan.count(p) > 1}):
        galat.append(f"Aturan ganda untuk pasangan {p}")

    # 5. Setiap kerusakan wajib punya aturan; gejala tanpa aturan hanya diberi peringatan.
    dipakai_k = {a["kerusakan"] for a in kb.aturan}
    dipakai_g = {a["gejala"] for a in kb.aturan}
    for k in kb.kerusakan:
        if k["kode"] not in dipakai_k:
            galat.append(f"Kerusakan {k['kode']} tidak punya aturan")
    for g in kb.gejala:
        if g["kode"] not in dipakai_g:
            peringatan.append(f"Gejala {g['kode']} tidak dipakai oleh aturan mana pun")
    return galat, peringatan


def muat_basis(jenis_id: str) -> BasisPengetahuan:
    """Memuat satu KB berdasarkan id jenis motor (nama berkas tanpa .json)."""
    path = KB_DIR / f"{jenis_id}.json"
    if not path.exists():
        raise KnowledgeBaseError(f"Basis pengetahuan '{jenis_id}' tidak ditemukan di {KB_DIR}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        kb = BasisPengetahuan(
            meta=data["meta"], gejala=data["gejala"], kerusakan=data["kerusakan"],
            aturan=data["aturan"], panduan=data.get("panduan"),
            kode_kedipan_mil=data.get("kode_kedipan_mil"),
        )
    except (json.JSONDecodeError, KeyError) as err:
        raise KnowledgeBaseError(f"Berkas {path.name} rusak atau tidak lengkap: {err}") from err

    galat, kb.peringatan = validasi(kb)
    if galat:
        raise KnowledgeBaseError(f"KB '{jenis_id}' tidak konsisten: " + "; ".join(galat))
    return kb


def daftar_jenis() -> list:
    """Daftar (id, nama) semua jenis motor, diurutkan menurut meta.urutan."""
    item = []
    for path in KB_DIR.glob("*.json"):
        meta = json.loads(path.read_text(encoding="utf-8"))["meta"]
        item.append((meta["urutan"], meta["id"], meta["nama"]))
    return [(i, nama) for _, i, nama in sorted(item)]
