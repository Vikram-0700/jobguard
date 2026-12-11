# JobGuard: Fake Job and Internship Posting Detector

**AI BuildFest 2026, Round 2**
**Problem statement:** PS 01 (Trust & Security)

## Team
- Kotrakona Vikram Reddy
- Bharathkumar R
- Saai Kirutthik SV
- Trishna G

## Links
- **Code repository:** https://github.com/Vikram-0700/jobguard
- **Demo video:** https://drive.google.com/file/d/12Bzqazz_M-sWP_6KIjMk7sfm-5SY6OX1/view?usp=sharing

## Problem and solution
Students and fresh graduates in India are often targeted by fake job and internship postings on WhatsApp, Telegram, Instagram and job boards. These scams ask for registration fees, move the conversation to WhatsApp, or use a free email address while claiming to be a big company.

JobGuard lets a student paste a posting. It returns:
- a risk score from 0 to 100 and a risk level (Low, Medium or High)
- the red flags, quoting the exact words from the posting
- a plain-English explanation
- advice on what to do next

The final score combines our trained model (60%) with a rule checker for known scam patterns (40%).

## How the dataset was prepared
We generated the dataset with Adaption's Invent-a-Dataset. We described the task: Indian job and internship postings in the style of LinkedIn, Naukri, Internshala, WhatsApp, Telegram and Instagram, with Hinglish and Indian currency formats, and a JSON answer for each (risk_score, risk_level, red_flags, explanation, advice). It produced 1000 rows, which we downloaded and checked.

- 828 rows had valid JSON: 625 High, 137 Low, 66 Medium.
- 172 rows had formatting errors, mostly a missing opening quote on a text field.
- In every valid row, the score matched the risk level.
- A sample of the data is in `dataset_sample.csv`.

Adaption's Adaptive Data then produced an augmented version of the dataset, which AutoScientist trained on.

## How we trained with Adaption
We used AutoScientist with the following settings:
- Base model: Qwen3.5 2B
- Method: LoRA, rank 32, alpha 64
- Epochs: 4

Results shown on the Adaption dashboard:
- AutoScientist reported a gain of 55.6%.
- Win rate: 56% for the adapted model vs 44% for the base model.
- Training loss fell steadily, and validation loss flattened without rising, so there was no sign of overfitting.

We downloaded the trained LoRA adapter and run it on top of the base model in a Streamlit app. Screenshots are in the `results/` folder.

## Results
We tested on 12 labelled postings that were not in the training data (5 scams, 3 borderline, 4 genuine).

| Method | Correct |
|---|---|
| Rules only | 6/12 |
| Trained model only | 9/12 |
| Final (model + rules) | 10/12 |

- All 5 scams were rated High.
- All 4 genuine postings were rated Low, so there were no false alarms.
- The misses were all borderline postings.

Full model answers are in `test_results.csv`.

## Limitations
- The training data was skewed toward scams, so the model rarely says Medium and can over-flag or miss borderline postings.
- The test set is only 12 postings, so the results are indicative, not statistically strong.
- About 17% of the generated rows had broken JSON, so the app uses a tolerant parser for the model's answers.
- Answers take about 30 seconds on a MacBook Air. A GPU would be better for real use.

## Real-world usefulness
A student can check a posting in seconds before sharing documents or paying money, and see exactly which phrases look suspicious. The same approach could be added to job boards or messaging apps as a first check.

## Run instructions
```
pip install -r requirements.txt
MODEL_PATH=<path to the downloaded adapter folder> streamlit run app.py
```
The adapter is loaded on top of the base model `Qwen/Qwen3.5-2B`, which downloads automatically the first time.
