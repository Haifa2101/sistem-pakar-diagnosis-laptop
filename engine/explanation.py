"""Fasilitas penjelasan (explanation facility): mengubah hasil inferensi menjadi teks/tabel."""
from __future__ import annotations

from .inference_engine import DiagnosisResult, KnowledgeBase

CF_LEVELS = {            # label di antarmuka -> nilai CF pengguna
    "Tidak": 0.0,
    "Sedikit yakin": 0.4,
    "Cukup yakin": 0.6,
    "Yakin": 0.8,
    "Sangat yakin": 1.0,
}


def percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def certainty_label(cf: float) -> str:
    """Kategori kepastian untuk membantu pembacaan hasil."""
    if cf >= 0.8:
        return "Sangat tinggi"
    if cf >= 0.6:
        return "Tinggi"
    if cf >= 0.4:
        return "Sedang"
    return "Rendah"


def fired_rules_table(result: DiagnosisResult, kb: KnowledgeBase) -> list[dict]:
    """Baris tabel aturan aktif + jejak perhitungan, siap dipakai st.dataframe()."""
    return [
        {
            "Aturan": fr.rule_id,
            "Gejala terpenuhi": f"{fr.symptom_code} - {kb.symptoms[fr.symptom_code]}",
            "CF pengguna": fr.cf_user,
            "CF pakar": fr.cf_expert,
            "CF aturan (user x pakar)": round(fr.cf_rule, 4),
            "CF gabungan": round(fr.cf_after, 4),
        }
        for fr in result.fired_rules
    ]


def explain_result(result: DiagnosisResult, kb: KnowledgeBase) -> str:
    """Penjelasan teks langkah demi langkah untuk satu kerusakan."""
    lines = [f"Kesimpulan: {result.damage_name} ({percent(result.cf_combined)}, "
             f"kepastian {certainty_label(result.cf_combined).lower()})", ""]
    lines.append("Aturan yang aktif (fired rules):")
    for fr in result.fired_rules:
        lines.append(
            f"- {fr.rule_id}: JIKA {fr.symptom_code} ({kb.symptoms[fr.symptom_code]}) "
            f"MAKA {result.damage_name}"
        )
        lines.append(f"    CF aturan = {fr.cf_user} x {fr.cf_expert} = {fr.cf_rule:.4f}")
        if fr.cf_before:
            lines.append(
                f"    CF gabungan = {fr.cf_before:.4f} + {fr.cf_rule:.4f} x (1 - {fr.cf_before:.4f})"
                f" = {fr.cf_after:.4f}"
            )
        else:
            lines.append(f"    CF gabungan awal = {fr.cf_after:.4f}")
    return "\n".join(lines)


def explain_no_result() -> str:
    return ("Tidak ada aturan yang cocok dengan gejala yang dipilih. "
            "Pilih minimal satu gejala yang benar-benar dialami, atau konsultasikan ke teknisi.")
