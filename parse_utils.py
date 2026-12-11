"""Read the model's / dataset's JSON answer, even when the explanation or advice
text is missing its quote marks (a problem we found in 17-22% of generated rows)."""
import json, re

def parse_completion(text):
    text = str(text)
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    raw = m.group(0)
    try:
        return json.loads(raw)
    except Exception:
        pass
    try:
        score = int(re.search(r'"risk_score"\s*:\s*(\d+)', raw).group(1))
        lvl = re.search(r'"risk_level"\s*:\s*"?(Low|Medium|High)', raw).group(1)
        fl = re.search(r'"red_flags"\s*:\s*\[(.*?)\]\s*,\s*"explanation"', raw, re.S).group(1)
        try:
            flags = json.loads("[" + fl + "]")
        except Exception:
            flags = [x.strip(' "') for x in re.split(r'"\s*,\s*"', fl) if x.strip(' "')]
        ex = re.search(r'"explanation"\s*:\s*(.*?)\s*,\s*"advice"\s*:', raw, re.S).group(1).strip()
        ad = re.search(r'"advice"\s*:\s*(.*)\}\s*$', raw, re.S).group(1).strip()
        clean = lambda s: s[1:-1] if len(s) > 1 and s[0] == '"' and s[-1] == '"' else s
        return {"risk_score": score, "risk_level": lvl, "red_flags": flags,
                "explanation": clean(ex).replace('\\"', '"'), "advice": clean(ad).replace('\\"', '"')}
    except Exception:
        return None
