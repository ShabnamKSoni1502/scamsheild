"""Retrain the SMS model with India-style training data.
Evaluate on UCI test and on the FROZEN tests/india_test.csv (never trained on, never used to choose settings)."""
import json
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_curve

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"
uci_tr = pd.read_csv(D / "sms_train.csv")
uci_te = pd.read_csv(D / "sms_test.csv")
ind_tr = pd.read_csv(ROOT / "tests" / "india_train.csv", encoding="utf-8")
ind_te = pd.read_csv(ROOT / "tests" / "india_test.csv", encoding="utf-8")
ind_tr["y"], ind_te["y"] = ind_tr["label"], ind_te["label"]


def key(t):
    return re.sub(r"\s+", " ", str(t).lower().strip())


# Safety check: no test message may appear in the training data
overlap = set(ind_tr["text"].map(key)) & set(ind_te["text"].map(key))
ind_tr = ind_tr[~ind_tr["text"].map(key).isin(overlap)]
print(f"exact overlap removed from india_train: {len(overlap)}")


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def metrics(y, s, thr=0.5):
    y = np.asarray(y)
    pred = s >= thr
    return {
        "pr_auc": round(float(average_precision_score(y, s)), 4),
        "fpr_at_95_recall": round(fpr_at_recall(y, s), 4),
        "recall": round(float(pred[y == 1].mean()), 3),
        "false_positive_rate": round(float(pred[y == 0].mean()), 3),
    }


def fit(india_weight):
    if india_weight == 0:
        texts, y, w = uci_tr["text"], uci_tr["y"], np.ones(len(uci_tr))
    else:
        texts = pd.concat([uci_tr["text"], ind_tr["text"]], ignore_index=True)
        y = pd.concat([uci_tr["y"], ind_tr["y"]], ignore_index=True)
        w = np.r_[np.ones(len(uci_tr)), np.full(len(ind_tr), float(india_weight))]
    vec = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)
    X = vec.fit_transform(texts)
    clf = LogisticRegression(C=10, max_iter=2000, class_weight="balanced")
    clf.fit(X, y, sample_weight=w)
    return vec, clf


def score(vec, clf, texts):
    return clf.predict_proba(vec.transform(texts))[:, 1]


MAIN_WEIGHT = 5  # chosen BEFORE looking at india_test results; the others are an ablation
results = {"india_train_rows": len(ind_tr), "india_test_rows": len(ind_te), "main_weight": MAIN_WEIGHT}
models = {}
for weight in [0, 1, 5, 20]:
    vec, clf = fit(weight)
    models[weight] = (vec, clf)
    results[f"india_weight_{weight}"] = {
        "uci_test": metrics(uci_te["y"], score(vec, clf, uci_te["text"])),
        "india_test": metrics(ind_te["y"], score(vec, clf, ind_te["text"])),
    }

vec, clf = models[MAIN_WEIGHT]
ind_te["score"] = score(vec, clf, ind_te["text"])
ind_te["pred"] = (ind_te["score"] >= 0.5).astype(int)
results["main_by_language_recall"] = {
    k: round(float(g["pred"].mean()), 3) for k, g in ind_te[ind_te.label == 1].groupby("language")}
results["main_by_category_false_positive_rate"] = {
    k: round(float(g["pred"].mean()), 3) for k, g in ind_te[ind_te.label == 0].groupby("category")}

print(json.dumps(results, indent=2, ensure_ascii=False))
(ROOT / "models").mkdir(exist_ok=True)
joblib.dump(([vec], clf), ROOT / "models" / "sms_model_v2.joblib")
(ROOT / "results" / "sms_v2.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
ind_te[ind_te.pred != ind_te.label].to_csv(ROOT / "results" / "india_errors_v2.csv", index=False, encoding="utf-8")