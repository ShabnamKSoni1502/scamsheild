"""ScamShield web app (Gradio). Run from the project root:  python app/app.py"""
import html
import json
import sys
from pathlib import Path

import gradio as gr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scamshield import analyze  # noqa: E402

COL = {"high": "#d93025", "unsure": "#e8a100", "low": "#188038"}
HEAD = {"high": "High risk: this looks like a scam",
        "unsure": "Unsure: treat with caution",
        "low": "Low risk: no strong scam signs"}


def sec(title, body):
    return f"<div style='margin-top:14px'><div style='font-weight:700;margin-bottom:4px'>{title}</div>{body}</div>"


def render(res):
    if not res["ok"]:
        return ("<div style='padding:14px;border:1px solid #e8a100;border-radius:10px'>"
                f"{html.escape(res['error'])}</div>")
    c, pct = COL[res["band"]], round(res["risk"] * 100)
    out = [
        f"<div style='border:2px solid {c};border-radius:12px;padding:14px'>"
        f"<div style='font-size:1.25rem;font-weight:700;color:{c}'>{HEAD[res['band']]}</div>"
        "<div style='margin:8px 0;height:12px;border-radius:6px;background:rgba(128,128,128,.25)'>"
        f"<div style='width:{pct}%;height:100%;border-radius:6px;background:{c}'></div></div>"
        f"<div style='font-size:.9rem;opacity:.8'>Risk score {pct}/100. This is a ranking score, not a calibrated "
        f"probability. Alert threshold: {res['thr']:.2f}.</div></div>"]

    if res["category"]:
        out.append(sec("Likely type", html.escape(res["category"])))

    if res["flags"]:
        li = "".join(f"<li>{html.escape(f)}</li>" for f in res["flags"])
        out.append(sec("Warning signs found", f"<ul style='margin:0;padding-left:20px'>{li}</ul>"))

    if res["trigger_strength"] and not res["only_url"]:
        spans = []
        for i, t in enumerate(res["clean_text"].split()):
            s = res["trigger_strength"].get(i)
            if s is None:
                spans.append(html.escape(t))
            else:
                a = 0.2 + 0.5 * s
                spans.append(f"<mark style='background:rgba(217,48,37,{a:.2f});color:inherit;"
                             f"border-radius:3px;padding:0 2px'>{html.escape(t)}</mark>")
        out.append(sec("Words that pushed the score up (message after cleaning)",
                       "<div style='line-height:1.7'>" + " ".join(spans) + "</div>"))

    for u in res["urls"]:
        if u["allowlisted"]:
            why = "In the top-10,000 most-visited domains, so treated as lower risk."
        elif u["reasons"]:
            why = "; ".join(html.escape(r) for r in u["reasons"])
        else:
            why = "No specific warning sign in the address itself."
        out.append(sec(f"Link: {html.escape(u['host'])}",
                       f"<div>Link risk {round(u['risk'] * 100)}/100. {why}</div>"))

    out.append(sec("What to do", html.escape(res["tip"]) + "<br><span style='opacity:.8'>"
                   + html.escape(res["report_tip"]) + "</span>"))
    for n in res["notes"]:
        out.append(f"<div style='margin-top:10px;font-size:.9rem;opacity:.85'>Note: {html.escape(n)}</div>")
    out.append("<div style='margin-top:12px;font-size:.8rem;opacity:.7'>Research demo, not a security product. "
               "It can be wrong. When in doubt, contact the sender through an official channel.</div>")
    return "".join(out)


def run(text, thr):
    return render(analyze(text, thr))


# ---------- Results tab, built from the saved result files so numbers cannot be mistyped ----------
def load(name):
    p = ROOT / "results" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def pick(d, prefix):
    for k, v in d.items():
        if k.startswith(prefix):
            return v
    return "n/a"


def results_markdown():
    parts = ["Every number below is read from the files in `results/`. Held-out test sets only; baselines sit next to "
             "the model."]
    b, m = load("sms_baselines.json"), load("sms_models.json")
    if b and m:
        parts += ["### SMS: UCI test set (774 messages, duplicates removed)",
                  "| Model | PR-AUC | False-positive rate at 95% recall |", "|---|---|---|",
                  f"| Keyword rules (baseline) | {b['rules']['pr_auc']} | {b['rules']['fpr_at_95_recall']} |",
                  f"| Naive Bayes (baseline) | {b['naive_bayes']['pr_auc']} | {b['naive_bayes']['fpr_at_95_recall']} |",
                  f"| Logistic regression, character n-grams | {m['char']['test_pr_auc']} | "
                  f"{m['char']['test_fpr_at_95_recall']} |"]
    ie, v2 = load("india_eval.json"), load("sms_v2.json")
    if ie and v2:
        w5 = v2["india_weight_5"]["india_test"]
        rows = ["### SMS: India-style test set (100 messages I wrote; never trained on)",
                "| Model | PR-AUC | Scam recall | False-alarm rate |", "|---|---|---|---|"]
        for key, label in [("rules", "Keyword rules (baseline)"), ("naive_bayes", "Naive Bayes (baseline)"),
                           ("logreg_char_ngrams", "Logistic regression, UCI data only")]:
            r = ie[key]
            rows.append(f"| {label} | {r['pr_auc']} | {pick(r, 'recall_at')} | {pick(r, 'false_positive_rate_at')} |")
        rows.append(f"| **Logistic regression + India training data (main)** | {w5['pr_auc']} | {w5['recall']} | "
                    f"{w5['false_positive_rate']} |")
        parts += rows
        parts.append("The UCI-only model drops from 0.997 to 0.61 here. That drop is the trap: UCI messages are old and "
                     "British, so scores on them say little about Indian messages. Adding my own training messages helps, "
                     "but both India sets were written by me (with AI drafting help) in a similar style, so treat 0.99 as "
                     "optimistic.")
    u = load("url_models_v3.json")
    if u and "host_only" in u:
        h = u["host_only"]
        parts += ["### URL model (host-name features only)",
                  "| Check | Result |", "|---|---|",
                  f"| PR-AUC, PhiUSIIL held-out domains | {h['A_phiusiil_test_pr_auc']} |",
                  f"| Held-out popular sites (Tranco) flagged | {h['B2_heldout_tranco_with_paths_flagged']} |",
                  f"| Phishing vs popular sites: false-positive rate at 95% recall | "
                  f"{h['C_phish_vs_tranco_with_paths']['fpr_at_95_recall']} |",
                  "The URL model is weak and is used as a minor signal. A model using the full URL scored 0.996 on "
                  "PhiUSIIL but flagged most real sites with paths; it learned a dataset shortcut, so I dropped it."]
    a = load("adversarial.json")
    if a:
        rows = ["### Adversarial tests (scam messages from the India test set, obfuscated by me)",
                "| Attack | Recall without cleaning | Recall with cleaning |", "|---|---|---|"]
        for k, v in a.items():
            if isinstance(v, dict) and "recall_no_normalisation" in v:
                rows.append(f"| {k} | {v['recall_no_normalisation']} | {v['recall_with_normalisation']} |")
        parts += rows
    return "\n\n".join(parts)


MODEL_CARD = """
## What ScamShield is
A research demo that gives a quick second opinion on SMS, WhatsApp text and links. It is **not** a security product
and must not be your only check.

## How it works
1. Text is cleaned (look-alike letters, hidden characters, spaced-out letters).
2. A character n-gram logistic-regression model scores the message. It was trained on the UCI SMS Spam Collection
   (duplicates removed) plus 120 India-style messages I wrote.
3. Links are scored by a hostname-only gradient-boosting model, with a popular-domain list (Tranco top 10,000). Link
   shorteners and free hosting sites are never treated as trusted.
4. The score is explained by removing each word and seeing how much the score falls. Plain-language warning signs and a
   scam type are shown next to it.

## What it cannot do
- Read images, screenshots, QR codes, voice calls or attachments.
- Handle languages other than English, Hindi (Devanagari) and Hinglish.
- Recognise brand-new scam styles it has never seen. It learned from a small set of examples.
- Verify whether a bank, company or phone number is real.
- Give a probability. The score ranks messages; it is not calibrated.

## When it is likely to be wrong
- **Genuine bank alerts, OTPs and delivery messages can be flagged.** On my India test set about 1 in 8 genuine
  messages was a false alarm. These messages are full of amounts and numbers, which the first model learned to treat as
  spam.
- **Real scammers write differently from my test messages.** Both my training and test messages were written by me
  with AI drafting help in a similar style, so the reported accuracy is probably too high for real-world messages.
- **Very short messages** and messages that mix scripts or contain unusual slang.
- **The link check is weak.** At 95% scam recall it would block most genuine sites. Scam pages on popular hosting
  sites are not caught by the domain check, and a brand-new genuine site looks suspicious.
- **Attacks I did not test.** I tried look-alike letters, spaced letters, hidden characters and digit swaps on a short
  list of keywords. A determined attacker has many other options.

## Data and fairness notes
- UCI SMS data is old and mostly British, which is why it does not transfer to Indian messages.
- PhiUSIIL phishing URLs differ from real sites in ways unrelated to phishing; I only use URL-text features and test on
  held-out domains.
- No language model is used, so there is no prompt-injection risk from hidden instructions in a message.

## Privacy
This app does not store the messages you paste. The host's own server logs are outside my control, so do not paste
real personal details, OTPs or account numbers.

## If you think you have been scammed
Call **1930** (national cyber-crime helpline) and report at **cybercrime.gov.in**. Tell your bank straight away.
"""

EXAMPLES = [
    ["Dear customer, your SBI account will be blocked today. Update KYC at http://sbi-kyc-update.example.com"],
    ["Rs 1,250.00 debited from A/c XX4821 on 12-Dec-26. Avl bal Rs 15,420.55. Not you? Call 1800-XXX-XXXX."],
    ["Aapka bijli bill pending hai. Aaj raat connection kat jayega. Turant 98XXXXXXXX par call karein."],
    ["Your OTP is 483920. Do not share it with anyone."],
    ["http://paytm-refund-claim.in/offer?id=88231"],
    ["Your \u041aYC is p\u0435nding. Click http://bit.ly/3xYz12 to avoid block"],
]

with gr.Blocks(title="ScamShield", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# ScamShield\nPaste an SMS, WhatsApp message or link. You get a risk score, the words and warning "
                "signs behind it, the likely scam type and a safe next step. *Research demo. It can be wrong.*")
    with gr.Tab("Check a message"):
        box = gr.Textbox(lines=5, label="Message or link",
                         placeholder="Paste the message here (English, Hindi or Hinglish)")
        thr = gr.Slider(0.2, 0.9, value=0.5, step=0.05,
                        label="Alert threshold (lower catches more scams but raises false alarms)")
        btn = gr.Button("Check", variant="primary")
        out = gr.HTML()
        gr.Examples(examples=EXAMPLES, inputs=[box], label="Try an example (synthetic)")
        btn.click(run, [box, thr], out)
        thr.release(run, [box, thr], out)
    with gr.Tab("Results"):
        gr.Markdown(results_markdown())
    with gr.Tab("Limitations / Model card"):
        gr.Markdown(MODEL_CARD)

if __name__ == "__main__":
    demo.launch()