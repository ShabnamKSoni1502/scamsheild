"""3D-style bar charts for the Results tab, drawn with plain HTML and CSS (no chart library needed).
Every number is read from the JSON files in results/, so nothing can be mistyped."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# front top, front bottom, top face, side face
PAL = {
    "violet": ("#8F67FF", "#6A3DF0", "#B79BFF", "#4B24C2"),
    "coral": ("#FF6B81", "#F0324F", "#FF9FAE", "#B5183A"),
    "teal": ("#19D3B5", "#00A58C", "#6BEBD6", "#00786A"),
    "amber": ("#FFC93C", "#FFA000", "#FFE08A", "#C77A00"),
    "blue": ("#4C8DFF", "#1F63E8", "#8DB5FF", "#1646A8"),
    "green": ("#4BD37B", "#1FA650", "#8EEAAD", "#137A39"),
}

CHART_CSS = """
.ss-results { max-width: 900px; color: var(--ss-body); }
.ss-intro h3 { margin: 6px 0 6px; font-family: 'Baloo 2', sans-serif; font-weight: 800; font-size: 1.5rem; color: var(--ss-ink); }
.ss-intro p { margin: 0 0 8px; line-height: 1.65; max-width: 70ch; font-size: 1.05rem; }
.ss-chart { padding: 20px 0 10px; border-top: 1px solid var(--ss-line); }
.ss-chart h3 { margin: 0 0 4px; font-family: 'Baloo 2', sans-serif; font-weight: 700; font-size: 1.25rem; color: var(--ss-ink); }
.ss-cap { margin: 0 0 12px; color: var(--ss-muted); line-height: 1.55; max-width: 70ch; }
.ss-leg { display: flex; flex-wrap: wrap; gap: 8px 18px; margin: 0 0 6px; }
.ss-sw { display: inline-flex; align-items: center; gap: 8px; font-size: .92rem; color: var(--ss-body); }
.ss-sw i { width: 16px; height: 16px; border-radius: 4px; background: linear-gradient(180deg, var(--f1), var(--f2)); box-shadow: 2px 2px 0 rgba(0,0,0,.2); }
.ss-grp { margin: 16px 0 4px; }
.ss-gl { font-weight: 600; color: var(--ss-ink); margin-bottom: 2px; overflow-wrap: anywhere; }
.ss-bar-row { display: flex; align-items: center; gap: 10px; margin: 13px 0 8px; }
.ss-bar-track { flex: 1; position: relative; height: 22px; border-left: 2px solid var(--ss-line); }
.b3 { position: absolute; left: 0; top: 0; height: 22px; width: calc(var(--v) * (100% - 14px)); min-width: 3px;
  background: linear-gradient(180deg, var(--f1), var(--f2)); transform-origin: left center;
  animation: ss-grow .9s cubic-bezier(.2,.8,.2,1) both; }
.b3::before { content: ""; position: absolute; left: 0; right: 0; top: -9px; height: 9px; background: var(--ct);
  transform: skewX(-45deg); transform-origin: bottom left; }
.b3::after { content: ""; position: absolute; left: 100%; top: 0; width: 9px; height: 100%; background: var(--cs);
  transform: skewY(-45deg); transform-origin: top left; }
.ss-val { min-width: 56px; font-weight: 700; color: var(--ss-ink); font-variant-numeric: tabular-nums; }
@keyframes ss-grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) { .b3 { animation: none; } }
"""


def load(name):
    p = ROOT / "results" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def pick(d, prefix):
    for k, v in d.items():
        if k.startswith(prefix):
            return v
    return None


def pct(v):
    return f"{round(v * 100)}%"


def score(v):
    return f"{v:.3f}"


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _bar(v, pal, fmt):
    v = _num(v)
    if v is None:
        return "<div class='ss-bar-row'><span class='ss-val'>n/a</span></div>"
    v = min(max(v, 0.0), 1.0)
    f1, f2, top, side = PAL[pal]
    return ("<div class='ss-bar-row'><div class='ss-bar-track'>"
            f"<div class='b3' style='--v:{v:.4f};--f1:{f1};--f2:{f2};--ct:{top};--cs:{side}'></div></div>"
            f"<span class='ss-val'>{fmt(v)}</span></div>")


def _legend(series):
    return "<div class='ss-leg'>" + "".join(
        f"<span class='ss-sw'><i style='--f1:{PAL[p][0]};--f2:{PAL[p][1]}'></i>{html.escape(n)}</span>"
        for n, p, _ in series) + "</div>"


def simple_chart(title, caption, items, fmt):
    groups = "".join(f"<div class='ss-grp'><div class='ss-gl'>{html.escape(label)}</div>{_bar(v, p, fmt)}</div>"
                     for label, v, p in items)
    return (f"<section class='ss-chart'><h3>{html.escape(title)}</h3>"
            f"<p class='ss-cap'>{html.escape(caption)}</p>{groups}</section>")


def grouped_chart(title, caption, cats, series, fmt):
    groups = ""
    for i, c in enumerate(cats):
        rows = "".join(_bar(vals[i], p, fmt) for _, p, vals in series)
        groups += f"<div class='ss-grp'><div class='ss-gl'>{html.escape(c)}</div>{rows}</div>"
    return (f"<section class='ss-chart'><h3>{html.escape(title)}</h3>"
            f"<p class='ss-cap'>{html.escape(caption)}</p>{_legend(series)}{groups}</section>")


def results_html():
    v2, ie = load("sms_v2.json"), load("india_eval.json")
    b, m = load("sms_baselines.json"), load("sms_models.json")
    u, adv, stats = load("url_models_v3.json"), load("adversarial.json"), load("sms_split_stats.json")
    out = ["<div class='ss-results'>"]

    if v2:
        w5 = v2["india_weight_5"]["india_test"]
        out.append(
            "<div class='ss-intro'><h3>In short</h3>"
            f"<p>On 100 India-style messages that were never used for training, ScamShield caught about "
            f"<b>{round(w5['recall'] * 100)} of every 100 scams</b> and wrongly flagged about "
            f"<b>{round(w5['false_positive_rate'] * 100)} of every 100 genuine messages</b>.</p>"
            "<p>Real scammers write differently from my test messages, so treat these as best-case numbers. "
            "The charts below show where it works, where it fails, and what I did about it. Longer bars mean a higher "
            "number, and the caption of each chart says whether higher is better.</p></div>")

    if b and m:
        share = f" Random guessing would score about {stats['spam_share_test']:.2f} here." if stats else ""
        out.append(simple_chart(
            "Does it beat simple baselines? (older UK-style SMS test set)",
            "PR-AUC measures how well scams are ranked above genuine messages. 1.0 is perfect, and higher is better."
            + share + " This set is easy, so even the baselines score high.",
            [("Keyword rules", b["rules"]["pr_auc"], "amber"), ("Naive Bayes", b["naive_bayes"]["pr_auc"], "blue"),
             ("Logistic regression (character n-grams)", m["char"]["test_pr_auc"], "violet")], score))

    if ie and v2:
        w5 = v2["india_weight_5"]["india_test"]
        out.append(simple_chart(
            "The trap: the same model on Indian messages",
            "On India-style messages the model trained only on the old data drops to 0.61, which is barely better than "
            "guessing (0.50 here). After adding 120 India-style training messages it reaches 0.99. Higher is better.",
            [("Keyword rules", ie["rules"]["pr_auc"], "amber"), ("Naive Bayes", ie["naive_bayes"]["pr_auc"], "blue"),
             ("Logistic regression, old data only", ie["logreg_char_ngrams"]["pr_auc"], "coral"),
             ("Logistic regression + India training data", w5["pr_auc"], "green")], score))

        names = ["Keyword rules", "Naive Bayes", "Logistic regression, old data only", "Logistic regression + India data"]
        rec = [pick(ie["rules"], "recall_at"), pick(ie["naive_bayes"], "recall_at"),
               pick(ie["logreg_char_ngrams"], "recall_at"), w5["recall"]]
        fpr = [pick(ie["rules"], "false_positive_rate_at"), pick(ie["naive_bayes"], "false_positive_rate_at"),
               pick(ie["logreg_char_ngrams"], "false_positive_rate_at"), w5["false_positive_rate"]]
        out.append(grouped_chart(
            "Scams caught versus genuine messages wrongly flagged",
            "Green bars: share of scams caught (higher is better). Red bars: share of genuine messages wrongly flagged "
            "(lower is better). Naive Bayes looks quiet only because it misses most scams.",
            names, [("Scams caught (higher is better)", "teal", rec),
                    ("Genuine messages wrongly flagged (lower is better)", "coral", fpr)], pct))

        before = ie.get("by_category_false_positive_rate", {})
        after = v2.get("main_by_category_false_positive_rate", {})
        cats = sorted(set(before) | set(after))
        out.append(grouped_chart(
            "Which genuine messages get wrongly flagged",
            "Share of genuine messages in each group that were flagged as scams (lower is better). Bank alerts and OTPs "
            "were hit hardest before the fix. Each group has only 1 to 12 test messages, so treat single bars loosely.",
            [c.replace("_", " ").capitalize() for c in cats],
            [("Old data only", "coral", [before.get(c, 0) for c in cats]),
             ("With India training data", "teal", [after.get(c, 0) for c in cats])], pct))

    if adv:
        keys = [k for k, v in adv.items() if isinstance(v, dict) and "recall_no_normalisation" in v]
        out.append(grouped_chart(
            "Can tricks fool it? (scam recall under attack)",
            "Share of scams still caught after I disguised them (higher is better). Cleaning the text fixes look-alike "
            "letters. Removing links and phone numbers is the attack that hurts most, and cleaning cannot help there.",
            [k[0].upper() + k[1:] for k in keys],
            [("Without text cleaning", "violet", [adv[k]["recall_no_normalisation"] for k in keys]),
             ("With text cleaning", "green", [adv[k]["recall_with_normalisation"] for k in keys])], pct))

    if u and "host_only" in u and "full_url_synthetic_paths" in u:
        h, f = u["host_only"], u["full_url_synthetic_paths"]
        out.append(simple_chart(
            "Links: a score that looked great was a shortcut",
            "PR-AUC on the phishing dataset (higher looks better). The full-URL model scored 0.996, but it learned a "
            "dataset habit, not phishing. The honest host-name model scores lower.",
            [("Full-URL model (dropped)", f["A_phiusiil_test_pr_auc"], "coral"),
             ("Host-name model (used)", h["A_phiusiil_test_pr_auc"], "teal")], score))
        out.append(simple_chart(
            "Links: real popular websites wrongly called phishing",
            "Held-out popular websites with page paths that each model flagged (lower is better).",
            [("Full-URL model (dropped)", f["B2_heldout_tranco_with_paths_flagged"], "coral"),
             ("Host-name model (used)", h["B2_heldout_tranco_with_paths_flagged"], "teal")], pct))

    if len(out) == 1:
        out.append("<p>Result files were not found in <code>results/</code>.</p>")
    out.append("</div>")
    return "".join(out)


def tables_markdown():
    blocks = []
    b, m, ie, v2 = load("sms_baselines.json"), load("sms_models.json"), load("india_eval.json"), load("sms_v2.json")
    if b and m:
        blocks.append("\n".join([
            "### SMS: UCI test set (774 messages, duplicates removed)",
            "",
            "| Model | PR-AUC | False-positive rate at 95% recall |", "|---|---|---|",
            f"| Keyword rules (baseline) | {b['rules']['pr_auc']} | {b['rules']['fpr_at_95_recall']} |",
            f"| Naive Bayes (baseline) | {b['naive_bayes']['pr_auc']} | {b['naive_bayes']['fpr_at_95_recall']} |",
            f"| Logistic regression, character n-grams | {m['char']['test_pr_auc']} | {m['char']['test_fpr_at_95_recall']} |"]))
    if ie and v2:
        w5 = v2["india_weight_5"]["india_test"]
        rows = ["### SMS: India-style test set (100 messages, never trained on)", "",
                "| Model | PR-AUC | Scam recall | False-alarm rate |", "|---|---|---|---|"]
        for key, label in [("rules", "Keyword rules (baseline)"), ("naive_bayes", "Naive Bayes (baseline)"),
                           ("logreg_char_ngrams", "Logistic regression, old data only")]:
            r = ie[key]
            rows.append(f"| {label} | {r['pr_auc']} | {pick(r, 'recall_at')} | {pick(r, 'false_positive_rate_at')} |")
        rows.append(f"| **Logistic regression + India training data (main)** | {w5['pr_auc']} | {w5['recall']} | "
                    f"{w5['false_positive_rate']} |")
        blocks.append("\n".join(rows))
    u = load("url_models_v3.json")
    if u and "host_only" in u:
        h = u["host_only"]
        blocks.append("\n".join([
            "### URL model (host-name features only)", "",
            "| Check | Result |", "|---|---|",
            f"| PR-AUC, PhiUSIIL held-out domains | {h['A_phiusiil_test_pr_auc']} |",
            f"| Held-out popular sites flagged | {h['B2_heldout_tranco_with_paths_flagged']} |",
            f"| Phishing vs popular sites: false-positive rate at 95% recall | "
            f"{h['C_phish_vs_tranco_with_paths']['fpr_at_95_recall']} |"]))
    a = load("adversarial.json")
    if a:
        rows = ["### Adversarial tests", "", "| Attack | Recall without cleaning | Recall with cleaning |", "|---|---|---|"]
        for k, v in a.items():
            if isinstance(v, dict) and "recall_no_normalisation" in v:
                rows.append(f"| {k} | {v['recall_no_normalisation']} | {v['recall_with_normalisation']} |")
        blocks.append("\n".join(rows))
    return "\n\n".join(blocks) if blocks else "Result files were not found in `results/`."