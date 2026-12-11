"""Run test_postings.csv through the trained model and the rules.
Usage:  MODEL_PATH=<model folder or HF repo> python run_tests.py
Works on a Mac, or on a free Colab / Kaggle GPU."""
import csv, json, os
from rules import run_rules, level
import model_utils

MODEL_PATH = os.environ.get("MODEL_PATH", "./model")
tok, model = model_utils.load(MODEL_PATH)

def ask(posting):
    parsed, raw = model_utils.answer(tok, model, posting)
    if parsed is None:
        print("   (could not read model answer):", raw[:200].replace("\n", " "))
    return parsed

rows = list(csv.DictReader(open("test_postings.csv", encoding="utf-8")))
rules_ok = model_ok = final_ok = 0
for r in rows:
    rs, _ = run_rules(r["posting"])
    res = ask(r["posting"])
    ms = int(res["risk_score"]) if res and "risk_score" in res else None
    fs = round(0.6 * ms + 0.4 * rs) if ms is not None else rs
    if rs >= 70:
        fs = max(fs, rs)
    exp = r["expected_level"]
    rules_ok += level(rs) == exp
    model_ok += ms is not None and level(ms) == exp
    final_ok += level(fs) == exp
    print(f"#{r['id']:>2} expected {exp:<6} rules {level(rs):<6} model {level(ms) if ms is not None else 'BAD JSON':<8} final {level(fs)}")
n = len(rows)
print(f"\nRules only: {rules_ok}/{n}   Model only: {model_ok}/{n}   Final (model + rules): {final_ok}/{n}")
