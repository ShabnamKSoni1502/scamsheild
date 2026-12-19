# AI use disclosure

I used **Claude (Anthropic)** as a coding and planning assistant. I directed the project, ran every experiment myself,
and made the decisions. Claude drafted most of the code and text. This file says specifically who did what.
Items in [square brackets] must be checked against what I actually did before I submit. I replace or delete them.

## How I worked with Claude

I gave Claude the Nexora brief and my background, asked which problem to pick, and then worked through the project in
steps. Claude wrote code and explanations in chat. I copied each file into my own repository, ran it on my computer,
and pasted the real output back. Claude then explained the result and proposed the next step. Nothing in the results
tables was typed by hand: every number comes from a script I ran.

## What I did

**Decisions I made**
- Chose problem B4 ScamShield after comparing it with the other options against my own background in cybersecurity.
- Chose to keep the India-style test set frozen and to train only on a separate set.
- Chose the host-name-only URL model after seeing the full-URL model fail on popular websites.
- Chose to deploy on Render after Hugging Face blocked Gradio Spaces on my free account, and added a Hugging Face landing
  page that redirects to the Render app.
- Asked for the product to be usable by ordinary people: a friendly interface, a dark mode, 3D result charts, an
  animated explanation of the limits, and a phone-friendly layout.

**Work I carried out**
- Set up the GitHub repository, the Python environment and the project structure.
- Downloaded the three datasets, fixed their folder layout, and ran the whole pipeline on my computer: cleaning,
  baselines, model training, the URL experiments, the India-style evaluation, the digit probe, retraining and the
  adversarial tests.
- Read each output and error file and reported them back, including the 50% false-alarm rate on genuine messages and
  the 95% popular-site flag rate, which led to the main findings.
- Debugged my own environment: two competing Python virtual environments, missing packages, and Git conflicts, a
  detached HEAD and rejected pushes, which I resolved without force-pushing to GitHub.
- Tried Hugging Face Spaces (access token, Git LFS, README settings, quota errors), found from its own settings page that
  Gradio is a paid option, and moved to Render.
- Deployed the live app on Render and tested it.
- Reviewed the results and wrote my own conclusions in "What failed".

**Writing and checking**
- [Edited about __ of the 220 drafted India-style messages in my own words. Fill in the real number or delete.]
- [Wrote __ messages of my own from scam patterns I have seen. Fill in or delete.]
- [Read the Hindi text and corrected __ phrases. Fill in or delete.]
- [Read through `src/scamshield.py`, `src/train_sms_v2.py` and `src/train_url_v3.py` and can explain them. Keep only if true.]

## What Claude did

| Area | What Claude did |
|---|---|
| Problem choice and plan | Compared the problems with my background, recommended B4, wrote a 5-day plan and the repository layout. |
| Git and setup | Gave the commands for the repo, environment, requirements and for fixing rejected pushes. |
| Data and SMS code | Wrote `scripts/download_data.py`, `src/prepare_sms.py`, `src/baselines.py`, `src/train_sms.py`, `src/train_sms_v2.py`. |
| URL code | Wrote `src/url_features.py`, `src/train_url.py`, `src/url_shift_check.py`, `src/train_url_v2.py`, `src/train_url_v3.py`, and explained why the first URL model was a dataset shortcut. |
| Evaluation code | Wrote `src/eval_india.py`, `src/digit_probe.py`, `src/adversarial.py`, `src/normalize.py` and spotted a bug in my spaced-letter cleaning rule. |
| Test messages | Drafted 100 India-style test messages and 120 training messages. |
| App engine | Wrote `src/scamshield.py` (scoring, word-removal explanation, warning signs, scam types, tips, Hindi phrases). |
| App interface | Wrote `app/app.py`, `app/charts.py` and `app/story.py` following my design requests. |
| Tests | Wrote `tests/test_engine.py`. |
| Deployment | Explained the hosting options and wrote the landing page. |
| Documents | Drafted the README, this file and my interview notes from my result files. |

## Things the AI got wrong and I had to catch or correct

- A spaced-letter cleaning rule that never matched three-letter words such as "K Y C". The adversarial results showed no
  effect, which made me question it. Fixed.
- A results page that printed table rows as plain text. I sent a screenshot and it was rebuilt as charts.
- A plan to host on a Hugging Face Gradio Space that does not work on a free account. I found this from the Space
  settings and moved to Render.

## Limits

Claude drafted the India-style messages and I edited them, so my training and test sets share a similar style. This
makes my reported accuracy optimistic, and I say so in the README.