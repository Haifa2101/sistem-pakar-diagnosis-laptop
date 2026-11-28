"""
Antarmuka Streamlit - Sistem Pakar Diagnosis Kerusakan Laptop/PC.

Jalankan dari folder root proyek:  streamlit run app/main.py
"""
import sys
from pathlib import Path

# Agar paket `engine` dapat diimpor ketika dijalankan lewat `streamlit run app/main.py`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st  # noqa: E402

from engine.explanation import (  # noqa: E402
    CF_LEVELS, certainty_label, explain_no_result, explain_result,
    fired_rules_table, percent,
)
from engine.inference_engine import (  # noqa: E402
    InvalidInputError, KnowledgeBaseError, diagnose, load_knowledge_base,
)

st.set_page_config(page_title="Sistem Pakar Diagnosis Laptop/PC", page_icon="💻", layout="wide")


@st.cache_resource
def get_knowledge_base():
    return load_knowledge_base()


def reset_form(symptom_codes):
    """Callback tombol reset: kembalikan semua pilihan gejala ke 'Tidak'."""
    for code in symptom_codes:
        st.session_state[f"sym_{code}"] = "Tidak"


def render_sidebar():
    with st.sidebar:
        st.header("Tentang Aplikasi")
        st.markdown(
            "Sistem pakar berbasis aturan dengan metode **Forward Chaining** "
            "dan **Certainty Factor (CF)**."
        )
        st.markdown(
            "**Pembuat**  \n"
            "Haifa Auliatul Pynkan  \n"
            "NIM 241011401848  \n"
            "Kelas 05TPLP012"
        )
        st.subheader("Skala keyakinan")
        for label, value in CF_LEVELS.items():
            st.write(f"- {label}: {value}")
        st.info(
            "Aplikasi ini bersifat edukatif untuk diagnosis awal. "
            "Nilai CF pakar merupakan estimasi penulis, bukan pengganti teknisi profesional."
        )


def render_results(results, kb):
    top = results[0]
    st.success(f"Dugaan kerusakan utama: **{top.damage_name}**")
    col1, col2 = st.columns(2)
    col1.metric("Tingkat kepastian (CF)", percent(top.cf_combined))
    col2.metric("Kategori", certainty_label(top.cf_combined))
    st.progress(float(top.cf_combined))

    st.subheader("Peringkat hasil diagnosis")
    ranking = [
        {
            "Peringkat": i,
            "Kode": r.damage_code,
            "Kerusakan": r.damage_name,
            "CF": round(r.cf_combined, 4),
            "Persentase": percent(r.cf_combined),
            "Kepastian": certainty_label(r.cf_combined),
        }
        for i, r in enumerate(results, start=1)
    ]
    st.dataframe(ranking, hide_index=True)
    st.bar_chart({r.damage_name: r.cf_combined for r in results})

    st.subheader("Detail, penjelasan, dan saran perbaikan")
    for i, result in enumerate(results[:3], start=1):
        damage = kb.damages[result.damage_code]
        with st.expander(f"{i}. {result.damage_name} - {percent(result.cf_combined)}", expanded=(i == 1)):
            st.write(damage["description"])
            st.markdown("**Saran perbaikan:**")
            for step in damage["solutions"]:
                st.markdown(f"- {step}")
            st.markdown("**Aturan yang aktif (fired rules):**")
            st.dataframe(fired_rules_table(result, kb), hide_index=True)
            st.markdown("**Jejak perhitungan:**")
            st.code(explain_result(result, kb), language="text")
    if len(results) > 3:
        st.caption(f"{len(results) - 3} kemungkinan lain dengan CF lebih rendah ada pada tabel peringkat.")


def main():
    st.title("💻 Sistem Pakar Diagnosis Kerusakan Laptop/PC")
    st.caption("Pilih gejala yang Anda alami dan seberapa yakin Anda, lalu tekan **Diagnosis**.")
    render_sidebar()

    try:
        kb = get_knowledge_base()
    except KnowledgeBaseError as exc:
        st.error(f"Basis pengetahuan gagal dimuat: {exc}")
        st.stop()

    codes = list(kb.symptoms)
    with st.form("form_gejala"):
        cols = st.columns(2)
        for idx, code in enumerate(codes):
            with cols[idx % 2]:
                st.selectbox(f"{code} - {kb.symptoms[code]}", list(CF_LEVELS), key=f"sym_{code}")
        submitted = st.form_submit_button("🔍 Diagnosis", type="primary")

    st.button("Reset pilihan", on_click=reset_form, args=(codes,))

    if not submitted:
        return

    user_cf = {c: CF_LEVELS[st.session_state[f"sym_{c}"]] for c in codes}
    if not any(user_cf.values()):
        st.warning("Belum ada gejala yang dipilih. Pilih minimal satu gejala dengan tingkat keyakinan selain 'Tidak'.")
        return

    try:
        results = diagnose(kb, user_cf)
    except InvalidInputError as exc:
        st.error(f"Input tidak valid: {exc}")
        return

    if not results:
        st.warning(explain_no_result())
        return
    render_results(results, kb)


main()
