"""JobGuard - checks job / internship postings for scam signs.
Run:  streamlit run app.py
Set MODEL_PATH to the folder (or Hugging Face repo) with the model trained on Adaption."""
import json, os, re
import streamlit as st
from rules import run_rules, level
import model_utils

MODEL_PATH = os.environ.get("MODEL_PATH", "./model")

SYSTEM = ("You check job and internship postings for fraud. Reply only with JSON using keys "
          "risk_score (0-100), risk_level, red_flags (list), explanation, advice.")

@st.cache_resource(show_spinner="Loading trained model (first time takes a while)...")
def load_model():
    try:
        return model_utils.load(MODEL_PATH)
    except Exception as e:
        return None, str(e)

def ask_model(tok, model, posting, email):
    parsed, _ = model_utils.answer(tok, model, posting, email)
    return parsed

st.set_page_config(page_title="JobGuard", page_icon="🛡️")
st.title("🛡️ JobGuard")
st.caption("Check a job or internship posting before you apply.")

posting = st.text_area("Paste the job / internship posting", height=220)
email = st.text_input("Recruiter email (optional)")

if st.button("Check posting", type="primary") and posting.strip():
    rule_score, flags = run_rules(posting, email)
    tok, model = load_model()
    if tok is None:
        st.error("Model error: " + str(model)[:400])
    result = ask_model(tok, model, posting, email) if tok else None

    if result:
        try:
            model_score = int(result.get("risk_score", rule_score))
        except Exception:
            model_score = rule_score
        final = round(0.6 * model_score + 0.4 * rule_score)
        if rule_score >= 70:
            final = max(final, rule_score)
    else:
        final = rule_score
        st.warning("Trained model not loaded, showing rule-based result only. "
                   f"Set MODEL_PATH (now: {MODEL_PATH}).")

    lvl = level(final)
    color = {"Low": "🟢", "Medium": "🟠", "High": "🔴"}[lvl]
    st.subheader(f"{color} Risk: {lvl} ({final}/100)")
    st.progress(final / 100)

    if result and result.get("explanation"):
        st.markdown("**Why (from our trained model)**")
        st.write(result["explanation"])
        for f in result.get("red_flags", []) or []:
            st.markdown(f"- {f}")

    if flags:
        st.markdown("**Red flags found in the text**")
        for f in flags:
            ev = f" — “{f.evidence}”" if f.evidence else ""
            st.markdown(f"- **{f.title}**{ev}  \n  _{f.why}_")
    elif lvl == "Low":
        st.success("No obvious red flags. Still check the company on its official website.")

    st.markdown("**What to do next**")
    st.write((result or {}).get("advice") or
             "Never pay money to get a job. Check the company on its official site, "
             "and only share documents after a verified offer.")
