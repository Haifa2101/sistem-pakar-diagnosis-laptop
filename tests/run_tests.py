"""Menjalankan skenario uji dari test_cases.json terhadap mesin inferensi.

Jalankan dari folder root proyek:  python tests/run_tests.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.inference_engine import InvalidInputError, diagnose, load_knowledge_base  # noqa: E402

TOLERANCE = 0.0005


def run_case(kb, case):
    """Kembalikan (status_aktual, top_damage, top_cf)."""
    try:
        results = diagnose(kb, case["input"])
    except InvalidInputError:
        return "error", None, None
    if not results:
        return "empty", None, None
    return "ok", results[0].damage_code, results[0].cf_combined


def main() -> int:
    kb = load_knowledge_base()
    cases = json.loads((ROOT / "tests" / "test_cases.json").read_text(encoding="utf-8"))
    failures = 0
    print(f"{'ID':<5}{'Diharapkan':<22}{'Keluaran aplikasi':<22}Status")
    for case in cases:
        exp = case["expected"]
        status, damage, cf = run_case(kb, case)

        if exp["status"] == "ok":
            expected_txt = f"{exp['top_damage']} {exp['top_cf']:.4f}"
            passed = (status == "ok" and damage == exp["top_damage"]
                      and abs(cf - exp["top_cf"]) <= TOLERANCE)
        else:
            expected_txt = exp["status"]
            passed = status == exp["status"]

        actual_txt = f"{damage} {cf:.4f}" if status == "ok" else status
        print(f"{case['id']:<5}{expected_txt:<22}{actual_txt:<22}{'SESUAI' if passed else 'GAGAL'}")
        failures += not passed

    print(f"\n{len(cases) - failures}/{len(cases)} skenario sesuai.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
