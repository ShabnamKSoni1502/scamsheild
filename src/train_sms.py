"""Train SMS models and compare feature sets (ablation). Pick the best on validation."""
import json
from pathlib import Path

import joblib
import pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_curve

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"
train = pd.read_csv(D / "sms_train.csv")
val = pd.read_csv(D / "sms_val.csv")
test = pd.read_csv(D / "sms_test.csv")


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def make_vecs(kind):
    word = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    char = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(2, 5),
                           min_df=2, sublinear_tf=True)
    return {"word": [word], "char": [char], "word+char": [word, char]}[kind]


results, models = {}, {}
for kind in ["word", "char", "word+char"]:
    vecs = make_vecs(kind)
    Xtr = hstack([v.fit_transform(train["text"]) for v in vecs]).tocsr()
    clf = LogisticRegression(C=10, max_iter=2000, class_weight="balanced")
    clf.fit(Xtr, train["y"])

    def score(df):
        X = hstack([v.transform(df["text"]) for v in vecs]).tocsr()
        return clf.predict_proba(X)[:, 1]

    sv, st = score(val), score(test)
    results[kind] = {
        "val_pr_auc": round(average_precision_score(val["y"], sv), 4),
        "test_pr_auc": round(average_precision_score(test["y"], st), 4),
        "test_fpr_at_95_recall": round(fpr_at_recall(test["y"], st), 4),
    }
    models[kind] = (vecs, clf)

best = max(results, key=lambda k: results[k]["val_pr_auc"])  # choose using VALIDATION only
results["selected_by_val"] = best
print(json.dumps(results, indent=2))

(ROOT / "models").mkdir(exist_ok=True)
joblib.dump(models[best], ROOT / "models" / "sms_model.joblib")
(ROOT / "results" / "sms_models.json").write_text(json.dumps(results, indent=2))