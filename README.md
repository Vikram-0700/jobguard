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

## Results

Tested on 12 labelled postings (5 scams, 3 borderline, 4 genuine):

| Method | Correct |
|---|---|
| Rules only | 6/12 |
| Trained model only | 9/12 |
| Final (model + rules) | 10/12 |

All 5 scams were rated High and all 4 genuine postings were rated Low. The misses were borderline postings.

AutoScientist reported a gain of 55.6%, with a win rate of 56% for the adapted model vs 44% for the base model.

### Training
![Win rate](results/win_rate.png)
![Loss curves](results/loss_curves.png)

### App demo
![Scam posting, top](results/app_scam.png)
![Scam posting, red flags](results/app_scam2.png)
![Genuine posting, top](results/app_genuine.png)
![Genuine posting, details](results/app_genuine2.png)

## Limitations
- The training data was skewed toward scams, so the model rarely says Medium and can over-flag or miss borderline postings.
- The test set is only 12 postings, so the results are indicative, not statistically strong.
- Trained on generated data, so it can miss new scam styles.
- It gives a risk level, not proof. Always check the company on its official website.
- Mostly English with some Hinglish.
