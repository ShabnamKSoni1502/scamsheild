"""Evaluate SMS models on my India-style test set (distribution shift)."""
import json
import re
from pathlib import Path

import joblib
import pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score, roc_curve
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
india = pd.read_csv(ROOT / "tests" / "india_test.csv", encoding="utf-8")
train = pd.read_csv(ROOT / "data" / "processed" / "sms_train.csv")
y = india["label"]


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def report(s, thr):
    pred = s >= thr
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    return {
        "pr_auc": round(average_precision_score(y, s), 4),
        "fpr_at_95_recall": round(fpr_at_recall(y, s), 4),
        f"recall_at_{thr}": round(tp / max((y == 1).sum(), 1), 3),
        f"false_positive_rate_at_{thr}": round(fp / max((y == 0).sum(), 1), 3),
    }


# Baseline 1: rules (same as baselines.py)
KEYWORDS = ["free", "win", "winner", "prize", "claim", "urgent", "cash", "offer",
            "call now", "txt", "reply", "congratulations", "guaranteed", "bonus"]
URL_RE = re.compile(r"(https?://|www\.)\S+", re.I)
PHONE_RE = re.compile(r"\b\d{5,}\b")


def rule_score(t):
    low = t.lower()
    s = sum(k in low for k in KEYWORDS) + 2 * bool(URL_RE.search(t)) + bool(PHONE_RE.search(t))
    return float(s)


# Baseline 2: Naive Bayes
nb = make_pipeline(TfidfVectorizer(lowercase=True), MultinomialNB()).fit(train["text"], train["y"])

# Main model (char n-gram logistic regression saved by train_sms.py)
vecs, clf = joblib.load(ROOT / "models" / "sms_model.joblib")
main_s = clf.predict_proba(hstack([v.transform(india["text"]) for v in vecs]).tocsr())[:, 1]

res = {
    "n_messages": len(india),
    "n_scam": int(y.sum()),
    "rules": report(india["text"].map(rule_score), 2.0),
    "naive_bayes": report(nb.predict_proba(india["text"])[:, 1], 0.5),
    "logreg_char_ngrams": report(main_s, 0.5),
}

india["score"] = main_s
india["pred"] = (main_s >= 0.5).astype(int)
res["by_language_recall_on_scams"] = {
    lang: round(float(g["pred"].mean()), 3) for lang, g in india[india.label == 1].groupby("language")}
res["by_category_false_positive_rate"] = {
    cat: round(float(g["pred"].mean()), 3) for cat, g in india[india.label == 0].groupby("category")}

print(json.dumps(res, indent=2, ensure_ascii=False))
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "india_eval.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
india[india.pred != india.label].to_csv(ROOT / "results" / "india_errors.csv", index=False, encoding="utf-8")