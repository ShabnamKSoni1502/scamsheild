"""URL model v2: adds Tranco benign domains to training and tests on HELD-OUT Tranco domains.
PhiUSIIL label: 1 = legit, 0 = phishing; flipped so phishing = 1."""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).parent))
from url_features import url_features

ROOT = Path(__file__).resolve().parents[1]


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def feats(urls):
    return pd.DataFrame([url_features(x) for x in urls])


def reg_domain(url):
    h = urlparse(url if "://" in str(url) else "http://" + str(url)).hostname or ""
    return ".".join(h.split(".")[-2:])


# ---- PhiUSIIL, domain-grouped split ----
u = pd.read_csv(ROOT / "data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv", usecols=["URL", "label"])
u = u.drop_duplicates("URL").reset_index(drop=True)
u["phish"] = 1 - u["label"]
u["group"] = u["URL"].map(reg_domain)
tr_i, te_i = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(u, groups=u["group"]))
ptr, pte = u.iloc[tr_i], u.iloc[te_i]

# ---- Tranco: ranks 1-30000 for training, 30001-35000 held out ----
t = pd.read_csv(ROOT / "data/raw/tranco/top-1m.csv", header=None, names=["rank", "domain"])
t_train, t_test = t.iloc[:30000]["domain"], t.iloc[30000:35000]["domain"]
tr_urls = ["https://" + d for d in t_train] + ["http://www." + d for d in t_train]
te_urls = ["https://" + d for d in t_test] + ["http://www." + d for d in t_test]

cols = [c for c in url_features("http://a.com").keys() if c not in ("is_https", "has_www")]

Xtr = pd.concat([feats(ptr["URL"])[cols], feats(tr_urls)[cols]], ignore_index=True)
ytr = pd.concat([ptr["phish"], pd.Series([0] * len(tr_urls))], ignore_index=True)

m = HistGradientBoostingClassifier(max_iter=200, random_state=42)
m.fit(Xtr, ytr)

# ---- Test A: PhiUSIIL held-out domains ----
Fte = feats(pte["URL"])[cols]
sA = m.predict_proba(Fte)[:, 1]
# ---- Test B: held-out Tranco domains (all benign) ----
sB = m.predict_proba(feats(te_urls)[cols])[:, 1]
# ---- Test C: held-out phishing + held-out Tranco benign (cross-source) ----
ph = pte["phish"].values == 1
yC = [1] * int(ph.sum()) + [0] * len(sB)
sC = list(sA[ph]) + list(sB)

res = {
    "A_phiusiil_test": {"pr_auc": round(average_precision_score(pte["phish"], sA), 4)},
    "B_heldout_tranco_flagged_as_phishing": round(float((sB > 0.5).mean()), 4),
    "C_phish_vs_heldout_tranco": {"pr_auc": round(average_precision_score(yC, sC), 4),
                                  "fpr_at_95_recall": round(fpr_at_recall(yC, sC), 4)},
}

hand = [
    ("scam", "https://sbi-kyc-update.example-secure.com/login"),
    ("scam", "http://192.168.10.5/hdfc/verify-account"),
    ("scam", "https://paytm-refund-claim.in/offer?id=88231&ref=sms"),
    ("scam", "http://xn--pytm-5na.com/kyc"),
    ("legit", "https://www.amazon.in/gp/help/customer/display.html?nodeId=201"),
    ("legit", "https://accounts.google.com/signin/v2/identifier?service=mail"),
    ("legit", "https://www.irctc.co.in/nget/train-search"),
    ("legit", "https://www.sbi.co.in/web/personal-banking"),
]
hp = m.predict_proba(feats([x[1] for x in hand])[cols])[:, 1]
res["hand_made"] = [{"type": k, "p_phish": round(float(p), 2), "url": url} for (k, url), p in zip(hand, hp)]

print(json.dumps(res, indent=2))
(ROOT / "models").mkdir(exist_ok=True)
joblib.dump((m, cols), ROOT / "models" / "url_model_v2.joblib")
(ROOT / "results" / "url_models_v2.json").write_text(json.dumps(res, indent=2))