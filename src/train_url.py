"""URL-only phishing model. Uses ONLY features computable from the URL string
(no page content, which would not exist at click time).
PhiUSIIL label: 1 = legitimate, 0 = phishing. We flip it so phishing = 1."""
import json
import math
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "raw" / "phiusiil" / "PhiUSIIL_Phishing_URL_Dataset.csv"
KEYWORDS = ["login", "verify", "secure", "account", "update", "bank", "kyc",
            "confirm", "password", "signin", "pay", "wallet", "free", "bonus"]


def entropy(s: str) -> float:
    if not s:
        return 0.0
    c = Counter(s)
    return -sum(v / len(s) * math.log2(v / len(s)) for v in c.values())


def url_features(url: str) -> dict:
    u = str(url).strip()
    p = urlparse(u if "://" in u else "http://" + u)
    host = (p.hostname or "").lower()
    path = p.path or ""
    labels = host.split(".") if host else []
    low = u.lower()
    return {
        "url_len": len(u),
        "host_len": len(host),
        "path_len": len(path),
        "n_dots": host.count("."),
        "n_subdomains": max(len(labels) - 2, 0),
        "n_hyphens_host": host.count("-"),
        "n_digits": sum(ch.isdigit() for ch in u),
        "digit_ratio": sum(ch.isdigit() for ch in u) / max(len(u), 1),
        "has_at": int("@" in u),
        "n_query_params": u.count("=") ,
        "n_percent": u.count("%"),
        "n_slashes": path.count("/"),
        "is_ip_host": int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))),
        "has_punycode": int("xn--" in host),
        "n_keywords": sum(k in low for k in KEYWORDS),
        "host_entropy": entropy(host),
        "tld_len": len(labels[-1]) if labels else 0,
        # these two are likely dataset artifacts (legit URLs here often start https://www.)
        "is_https": int(p.scheme == "https"),
        "has_www": int(host.startswith("www.")),
    }


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def report(y, s):
    return {"pr_auc": round(average_precision_score(y, s), 4),
            "fpr_at_95_recall": round(fpr_at_recall(y, s), 4)}


u = pd.read_csv(CSV, usecols=["URL", "label"])
n0 = len(u)
u = u.drop_duplicates("URL")
u["phish"] = 1 - u["label"]  # flip: PhiUSIIL 1=legit, 0=phish
feats = pd.DataFrame([url_features(x) for x in u["URL"]])
feats["phish"] = u["phish"].values
feats["group"] = [".".join((urlparse(x if "://" in str(x) else "http://" + str(x)).hostname or "").split(".")[-2:])
                  for x in u["URL"]]

# Split by registered domain so the same site never appears in both train and test
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr_idx, te_idx = next(gss.split(feats, groups=feats["group"]))
tr, te = feats.iloc[tr_idx], feats.iloc[te_idx]
overlap = len(set(tr["group"]) & set(te["group"]))

cols_all = [c for c in feats.columns if c not in ("phish", "group")]
cols_noart = [c for c in cols_all if c not in ("is_https", "has_www")]

results = {"rows_before_dedup": n0, "rows_after_dedup": len(u),
           "domain_overlap_train_test": overlap, "test_rows": len(te),
           "test_phish_share": round(float(te["phish"].mean()), 3)}

# Baseline 1: hand rules
def rule(r):
    return (2 * r.is_ip_host + r.has_at + (r.url_len > 75) + r.n_keywords
            + r.has_punycode + (r.n_subdomains > 2))
results["rules"] = report(te["phish"], te.apply(rule, axis=1))

# Baseline 2: logistic regression on the same features
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
lr.fit(tr[cols_all], tr["phish"])
results["logreg_all_feats"] = report(te["phish"], lr.predict_proba(te[cols_all])[:, 1])

# Main model: gradient boosting, with and without the likely-artifact features
for name, cols in [("hgb_all_feats", cols_all), ("hgb_no_https_www", cols_noart)]:
    m = HistGradientBoostingClassifier(max_iter=200, random_state=42)
    m.fit(tr[cols], tr["phish"])
    results[name] = report(te["phish"], m.predict_proba(te[cols])[:, 1])
    if name == "hgb_no_https_www":
        joblib.dump((m, cols), ROOT / "models" / "url_model.joblib")

print(json.dumps(results, indent=2))
(ROOT / "models").mkdir(exist_ok=True)
(ROOT / "results" / "url_models.json").write_text(json.dumps(results, indent=2))