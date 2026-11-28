"""
Mesin inferensi sistem pakar diagnosis kerusakan laptop/PC.

Metode:
  1. Forward Chaining  -> data-driven: dari gejala (fakta) menuju kerusakan (kesimpulan).
  2. Certainty Factor  -> menghitung tingkat kepastian tiap kerusakan.

Rumus CF:
  CF(rule)       = CF_user x CF_pakar
  CF(gabungan)   = CF_lama + CF_baru x (1 - CF_lama)   (untuk CF bernilai positif)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_KB_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"


# --------------------------------------------------------------------------- #
# Struktur data
# --------------------------------------------------------------------------- #
class KnowledgeBaseError(Exception):
    """Dilempar jika file basis pengetahuan tidak ada atau tidak konsisten."""


class InvalidInputError(ValueError):
    """Dilempar jika input pengguna (kode gejala / nilai CF) tidak valid."""


@dataclass(frozen=True)
class Rule:
    rule_id: str
    symptom_code: str
    damage_code: str
    cf_expert: float


@dataclass
class KnowledgeBase:
    symptoms: dict[str, str]          # kode gejala  -> nama gejala
    damages: dict[str, dict]          # kode kerusakan -> {name, description, solutions}
    rules: list[Rule]


@dataclass
class FiredRule:
    """Satu aturan yang aktif beserta jejak perhitungan CF-nya."""
    rule_id: str
    symptom_code: str
    damage_code: str
    cf_expert: float
    cf_user: float
    cf_rule: float        # cf_user x cf_expert
    cf_before: float      # CF gabungan sebelum aturan ini
    cf_after: float       # CF gabungan setelah aturan ini


@dataclass
class DiagnosisResult:
    damage_code: str
    damage_name: str
    cf_combined: float
    fired_rules: list[FiredRule] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Memuat & memvalidasi basis pengetahuan
# --------------------------------------------------------------------------- #
def _read_json(path: Path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError as exc:
        raise KnowledgeBaseError(f"File tidak ditemukan: {path}") from exc
    except json.JSONDecodeError as exc:
        raise KnowledgeBaseError(f"Format JSON tidak valid di {path}: {exc}") from exc


def load_knowledge_base(kb_dir: Path | str = DEFAULT_KB_DIR) -> KnowledgeBase:
    """Baca symptoms.json, damages.json, rules.json lalu validasi konsistensinya."""
    kb_dir = Path(kb_dir)
    symptoms = {s["code"]: s["name"] for s in _read_json(kb_dir / "symptoms.json")}
    damages = {d["code"]: d for d in _read_json(kb_dir / "damages.json")}
    rules = [
        Rule(r["id"], r["if_symptom"], r["then_damage"], float(r["cf_expert"]))
        for r in _read_json(kb_dir / "rules.json")
    ]
    kb = KnowledgeBase(symptoms, damages, rules)
    validate_knowledge_base(kb)
    return kb


def validate_knowledge_base(kb: KnowledgeBase) -> None:
    """Pastikan KB bebas konflik: tidak ada ID ganda, referensi yatim, atau CF di luar 0-1."""
    seen_ids, seen_pairs = set(), set()
    for rule in kb.rules:
        if rule.rule_id in seen_ids:
            raise KnowledgeBaseError(f"ID aturan ganda: {rule.rule_id}")
        seen_ids.add(rule.rule_id)

        if rule.symptom_code not in kb.symptoms:
            raise KnowledgeBaseError(f"{rule.rule_id}: gejala {rule.symptom_code} tidak terdaftar")
        if rule.damage_code not in kb.damages:
            raise KnowledgeBaseError(f"{rule.rule_id}: kerusakan {rule.damage_code} tidak terdaftar")
        if not 0.0 < rule.cf_expert <= 1.0:
            raise KnowledgeBaseError(f"{rule.rule_id}: CF pakar harus di (0, 1], bukan {rule.cf_expert}")

        pair = (rule.symptom_code, rule.damage_code)   # duplikasi pasangan gejala-kerusakan
        if pair in seen_pairs:
            raise KnowledgeBaseError(f"Aturan duplikat untuk pasangan {pair}")
        seen_pairs.add(pair)


# --------------------------------------------------------------------------- #
# Certainty Factor
# --------------------------------------------------------------------------- #
def combine_cf(cf_old: float, cf_new: float) -> float:
    """Gabungkan dua CF positif: CF_old + CF_new x (1 - CF_old)."""
    return cf_old + cf_new * (1.0 - cf_old)


# --------------------------------------------------------------------------- #
# Validasi input
# --------------------------------------------------------------------------- #
def clean_user_facts(kb: KnowledgeBase, user_cf: dict[str, float] | None) -> dict[str, float]:
    """
    Bersihkan input pengguna menjadi 'working memory' awal.
    - Input kosong/None  -> {}
    - Kode gejala tak dikenal atau CF di luar 0..1 -> InvalidInputError
    - Gejala ber-CF 0 dianggap tidak dialami dan dibuang
    """
    if not user_cf:
        return {}
    facts: dict[str, float] = {}
    for code, value in user_cf.items():
        if code not in kb.symptoms:
            raise InvalidInputError(f"Kode gejala tidak dikenal: {code!r}")
        try:
            value = float(value)
        except (TypeError, ValueError) as exc:
            raise InvalidInputError(f"Nilai keyakinan {code} bukan angka: {value!r}") from exc
        if not 0.0 <= value <= 1.0:
            raise InvalidInputError(f"Nilai keyakinan {code} harus 0-1, bukan {value}")
        if value > 0.0:
            facts[code] = value
    return facts


# --------------------------------------------------------------------------- #
# Forward Chaining + CF
# --------------------------------------------------------------------------- #
def forward_chaining(kb: KnowledgeBase, facts: dict[str, float]) -> list[DiagnosisResult]:
    """
    Siklus forward chaining:
      1. Working memory = gejala yang dialami pengguna (fakta).
      2. Cari aturan yang premisnya (gejala) ada di working memory -> aturan 'aktif'.
      3. Eksekusi aturan: hitung CF-nya lalu gabungkan ke kerusakan terkait.
      4. Ulangi sampai tidak ada aturan baru yang aktif.
    Hasil diurutkan dari CF tertinggi. Tanpa aturan cocok -> list kosong.
    """
    pending = list(kb.rules)                       # agenda aturan yang belum dieksekusi
    combined: dict[str, float] = {}                # damage_code -> CF gabungan
    fired: dict[str, list[FiredRule]] = {}         # damage_code -> aturan aktif

    while True:
        triggered = [r for r in pending if r.symptom_code in facts]
        if not triggered:
            break
        for rule in triggered:
            cf_user = facts[rule.symptom_code]
            cf_rule = cf_user * rule.cf_expert                      # CF aturan
            before = combined.get(rule.damage_code, 0.0)
            after = combine_cf(before, cf_rule) if before else cf_rule
            combined[rule.damage_code] = after
            fired.setdefault(rule.damage_code, []).append(
                FiredRule(rule.rule_id, rule.symptom_code, rule.damage_code,
                          rule.cf_expert, cf_user, cf_rule, before, after)
            )
            pending.remove(rule)

    results = [
        DiagnosisResult(code, kb.damages[code]["name"], cf, fired[code])
        for code, cf in combined.items()
    ]
    return sorted(results, key=lambda r: r.cf_combined, reverse=True)


def diagnose(kb: KnowledgeBase, user_cf: dict[str, float] | None) -> list[DiagnosisResult]:
    """Titik masuk utama: validasi input lalu jalankan forward chaining + CF."""
    return forward_chaining(kb, clean_user_facts(kb, user_cf))
