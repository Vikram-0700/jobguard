# JobGuard - Fake Job & Internship Detector (AI BuildFest 2026, PS 01)

Students lose money and personal data to fake jobs and internships. JobGuard lets a student paste a posting and see, before applying, how risky it is and why.

## How it works
1. **Dataset:** made with Adaption's Invent-a-Dataset from a written task description (`invent_prompt.txt`). It has genuine, fraudulent and borderline postings with a risk score, red flags, explanation and advice.
2. **Model:** trained with Adaption AutoScientist on that dataset. The model reads a posting and answers in JSON.
3. **Rule checks (`rules.py`):** simple checks for things like fees, WhatsApp-only contact, Aadhaar/bank requests and big-company names with Gmail addresses. They point to the exact words in the posting.
4. **App (`app.py`):** Streamlit page. Final score mixes the model score (60%) and the rule score (40%).

## Run
```
pip install -r requirements.txt
export MODEL_PATH=<your trained model folder or Hugging Face repo>
streamlit run app.py
```
Try the examples in `samples.txt`.

## Limits
- Trained on generated data, so it can miss new scam styles.
- It gives a risk level, not proof. Always check the company on its official website.
- Mostly English with some Hinglish.
