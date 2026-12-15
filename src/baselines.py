"""Two baselines for SMS spam: keyword rules and Naive Bayes on TF-IDF."""
import json
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score, roc_curve
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"
train = pd.read_csv(D / "sms_train.csv")
test = pd.read_csv(D / "sms_test.csv")

# ---- Baseline 1: hand-written rules (no learning) ----
KEYWORDS = ["free", "win", "winner", "prize", "claim", "urgent", "cash", "offer",
            "call now", "txt", "reply", "congratulations", "guaranteed", "bonus"]
URL_RE = re.compile(r"(https?://|www\.)\S+", re.I)
PHONE_RE = re.compile(r"\b\d{5,}\b")


def rule_score(text: str) -> float:
    t = text.lower()
    score = sum(k in t for k in KEYWORDS)
    score += 2 * bool(URL_RE.search(text))
    score += 1 * bool(PHONE_RE.search(text))
    score += 1 * (sum(c.isupper() for c in text) > 0.3 * max(len(text), 1))
    return float(score)


def fpr_at_recall(y_true, scores, target_recall=0.95):
    fpr, tpr, _ = roc_curve(y_true, scores)
    ok = [f for f, t in zip(fpr, tpr) if t >= target_recall]
    return float(min(ok)) if ok else 1.0


results = {}

rule_scores = test["text"].map(rule_score)
results["rules"] = {
    "pr_auc": round(average_precision_score(test["y"], rule_scores), 4),
    "fpr_at_95_recall": round(fpr_at_recall(test["y"], rule_scores), 4),
}

# ---- Baseline 2: Naive Bayes on word TF-IDF ----
nb = make_pipeline(TfidfVectorizer(lowercase=True, ngram_range=(1, 1)), MultinomialNB())
nb.fit(train["text"], train["y"])
nb_scores = nb.predict_proba(test["text"])[:, 1]
results["naive_bayes"] = {
    "pr_auc": round(average_precision_score(test["y"], nb_scores), 4),
    "fpr_at_95_recall": round(fpr_at_recall(test["y"], nb_scores), 4),
}

print(json.dumps(results, indent=2))
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "sms_baselines.json").write_text(json.dumps(results, indent=2))