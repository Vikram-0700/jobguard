"""Run test_postings.csv through the trained model and the rules.
Usage:  MODEL_PATH=<model folder or HF repo> python run_tests.py
Works on a Mac, or on a free Colab / Kaggle GPU."""
import csv, json, os, re, sys
import torch
from transformers import AutoTokenizer
from rules import run_rules, level
from parse_utils import parse_completion

MODEL_PATH = os.environ.get("MODEL_PATH", "./model")
tok = AutoTokenizer.from_pretrained(MODEL_PATH)
if os.path.exists(os.path.join(MODEL_PATH, "adapter_config.json")):
    from peft import AutoPeftModelForCausalLM
    model = AutoPeftModelForCausalLM.from_pretrained(MODEL_PATH, torch_dtype="auto", device_map="auto")
else:
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, torch_dtype="auto", device_map="auto")

def ask(posting):
    msgs = [{"role": "user", "content": posting}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").to(model.device)
    out = model.generate(**ids, max_new_tokens=400, do_sample=False)
    text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    return parse_completion(text)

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
