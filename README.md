---
title: ScamShield
emoji: 🛡️
colorFrom: indigo
colorTo: yellow
sdk: gradio
sdk_version: 6.33.1
app_file: app/app.py
python_version: "3.12"
pinned: false
---
# ScamShield

SMS, URL and WhatsApp scam triage for India-style messages.
Built for the Nexora AI Lab screening (Problem B4).

## Status
Work in progress.

## Planned sections
- Problem and approach
- How to run (3 commands)
- Results table (baselines vs model)
- The trap and how I handled it
- What failed
- Limitations
- AI use disclosure (see AI_USE.md)
## Progress log
- Day 1: SMS data deduplicated: 5,572 rows before, 5,157 after (415 duplicates removed, 0 label conflicts).
  Split 70/15/15 after deduplication.
  Baselines on test set (774 messages):
  | Model | PR-AUC | FPR @ 95% recall |
  |---|---|---|
  | Keyword rules | 0.843 | 0.071 |
  | Naive Bayes (word TF-IDF) | 0.936 | 0.128 |
- Day 2 (SMS): Logistic regression, test set (774 messages):
  | Features | Val PR-AUC | Test PR-AUC | FPR @ 95% recall |
  |---|---|---|---|
  | word 1-2 grams | 0.975 | 0.987 | 0.006 |
  | char 2-5 grams (selected on validation) | 0.989 | 0.997 | 0.000 |
  | word + char | 0.988 | 0.997 | 0.000 |
  Caveat: the UCI test set is easy, so these are expected to drop on my India-style messages.
## URL data: what I removed and why
PhiUSIIL has 56 columns. I kept only the raw URL and the label, and computed my own features from the URL
string. I dropped 29 page-content columns (e.g. LineOfCode, HasPasswordField, NoOfJS) because they require
downloading the page, which is not possible at click time. I also dropped 4 derived columns
(URLSimilarityIndex, TLDLegitimateProb, CharContinuationRate, URLCharProb) as they are not simple URL-string features.
425 duplicate URLs were removed. Train/test split is by domain so the same site never appears in both.
- Day 2 (URL): Full-URL model scored PR-AUC 0.996 on PhiUSIIL but flagged 95% of top-5000 Tranco domains.
  Cause: PhiUSIIL legitimate and phishing URLs differ in path style, which does not reflect real-world links.
  Added Tranco benign training data (flag rate fell to 11%), then compared host-only vs full-URL with synthetic paths.
  The full-URL model still flagged 70% of held-out legit sites with paths; the host-only model flagged 1.3%.
  Host-only PR-AUC on PhiUSIIL is 0.727 (vs 0.996), so about 27 points of the original score came from the path shortcut.
  Remaining weaknesses: FPR at 95% recall is 0.755 on phishing-vs-Tranco; a legitimate Google sign-in URL scored 0.76.
### India-style test set (100 synthetic messages: 50 scam, 50 genuine; English, Hinglish, Hindi)
| Model | PR-AUC | Recall @ 0.5 | False-positive rate @ 0.5 |
|---|---|---|---|
| Keyword rules | 0.789 | 0.56 | 0.02 |
| Naive Bayes | 0.706 | 0.14 | 0.02 |
| Logistic regression (char n-grams) | 0.613 | 0.62 | 0.50 |

Random guessing scores about 0.5 PR-AUC on this set. The model that scored 0.997 on the UCI test set falls to 0.61.
False positives on genuine messages: bank alerts 83%, OTP 67%, delivery 62%.
Recall on scams by language: English 77%, Hindi 40%, Hinglish 27%.
Sample is small (100 messages), so per-category numbers are rough.

- The SMS model trained on UCI scored PR-AUC 0.997 on the UCI test set but 0.613 on my India-style set
  (random guessing is about 0.5 there). It flagged 50% of genuine messages, mostly bank alerts (10 of 12),
  OTP messages (8 of 12) and deliveries (5 of 8). In the error file, every false alarm scored higher (0.50-0.97)
  than every missed scam (0.03-0.44), so raising or lowering the threshold cannot fix this.
- Likely cause (not yet proven): UCI spam is full of prices, numbers and "call now", and UCI genuine
  messages are casual chats. The model appears to treat amounts and digits as spam, and genuine bank
  alerts are full of both.
- 11 of 19 missed scams were Hinglish or Hindi, a language the training data never contained. English scams
  without links or prize words (fake SIM deactivation, cyber-crime call, "share the OTP to get a refund") were also missed.
- Digit probe (4 message pairs, identical wording with and without digits/amounts): adding digits raised the spam
  score from 0.10-0.26 to 0.45-0.91. This supports the hypothesis that the UCI-trained model treats numbers and
  amounts as spam signals, which makes genuine bank alerts look like spam. Only 4 pairs were tested.

### SMS model after adding India-style training data (frozen India test set, 100 messages)
| Model | UCI test PR-AUC | India test PR-AUC | India recall | India false-positive rate |
|---|---|---|---|---|
| UCI only | 0.997 | 0.613 | 0.62 | 0.50 |
| + India train (weight 5, chosen before testing) | 0.995 | 0.990 | 0.98 | 0.12 |

India recall by language: English 97%, Hindi 100%, Hinglish 100%.
Weights 1 and 20 are shown in results/sms_v2.json as an ablation. Weight 20 lowers false alarms
(0.08) but reduces UCI recall (0.927).
Caveat: both the India training and test sets were written by me (with AI drafting help) in a similar style,
so these numbers are likely optimistic for real scam messages.  
=======
**Live demo:** https://scamsheild-sd3u.onrender.com/
**Landing page:** https://huggingface.co/spaces/ShiaS09/scamshield
The app runs on Render's free tier, so after a quiet period the first load can take about a minute.