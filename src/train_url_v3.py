"""URL model v3: compares host-only features vs full-URL features with synthetic benign paths.
Tests on HELD-OUT Tranco domains, with and without paths. PhiUSIIL label: 1=legit, 0=phishing (flipped)."""
import json
import random
import sys
from pathlib import Path
from urllib.parse import urlparse

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, str(Path(__file__).parent))
from url_features import host_features, url_features

ROOT = Path(__file__).resolve().parents[1]
random.seed(42)

# SYNTHETIC benign paths (invented by me; disclosed in README). Train and test use different templates.
TRAIN_PATHS = ["/", "/login", "/help/contact", "/products/item?id=123", "/account/settings",
               "/news/2024/05/story-title", "/search?q=test&page=2", "/en/support/article/1234",
               "/about-us", "/category/electronics/phones?sort=price"]
TEST_PATHS = ["/home", "/signin?next=/dashboard", "/support/faq/payments", "/blog/2023/12/how-to-guide",
              "/store/product/5521?ref=nav", "/user/profile/edit", "/docs/getting-started",
              "/en-in/offers", "/track-order?id=99812", "/careers/jobs/engineering"]


def fpr_at_recall(y, s, target=0.95):
    fpr, tpr, _ = roc_curve(y, s)
    ok = [f for f, t in zip(fpr, tpr) if t >= target]
    return float(min(ok)) if ok else 1.0


def feat_df(urls, feat):
    return pd.DataFrame([feat(x) for x in urls])


def reg_domain(url):
    h = urlparse(url if "://" in str(url) else "http://" + str(url)).hostname or ""
    return ".".join(h.split(".")[-2:])


def with_paths(domains, paths):
    return [f"https://www.{d}{random.choice(paths)}" for d in domains]


u = pd.read_csv(ROOT / "data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv", usecols=["URL", "label"])
u = u.drop_duplicates("URL").reset_index(drop=True)
u["phish"] = 1 - u["label"]
u["group"] = u["URL"].map(reg_domain)
tr_i, te_i = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(u, groups=u["group"]))
ptr, pte = u.iloc[tr_i], u.iloc[te_i]
ph = pte["phish"].values == 1

t = pd.read_csv(ROOT / "data/raw/tranco/top-1m.csv", header=None, names=["rank", "domain"])
tr_dom, te_dom = list(t.iloc[:30000]["domain"]), list(t.iloc[30000:35000]["domain"])
tr_tranco = (["https://" + d for d in tr_dom] + ["https://www." + d for d in tr_dom]
             + with_paths(tr_dom, TRAIN_PATHS))
te_bare = ["https://" + d for d in te_dom]
te_paths = with_paths(te_dom, TEST_PATHS)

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

all_res = {}
variants = {
    "host_only": (host_features, list(host_features("http://a.com").keys())),
    "full_url_synthetic_paths": (url_features,
                                 [c for c in url_features("http://a.com") if c not in ("is_https", "has_www")]),
}
for name, (feat, cols) in variants.items():
    Xtr = pd.concat([feat_df(ptr["URL"], feat)[cols], feat_df(tr_tranco, feat)[cols]], ignore_index=True)
    ytr = pd.concat([ptr["phish"].reset_index(drop=True), pd.Series([0] * len(tr_tranco))], ignore_index=True)
    m = HistGradientBoostingClassifier(max_iter=200, random_state=42).fit(Xtr, ytr)

    sA = m.predict_proba(feat_df(pte["URL"], feat)[cols])[:, 1]
    sB1 = m.predict_proba(feat_df(te_bare, feat)[cols])[:, 1]
    sB2 = m.predict_proba(feat_df(te_paths, feat)[cols])[:, 1]
    yC = [1] * int(ph.sum()) + [0] * len(sB2)
    sC = list(sA[ph]) + list(sB2)
    hp = m.predict_proba(feat_df([x[1] for x in hand], feat)[cols])[:, 1]

    all_res[name] = {
        "A_phiusiil_test_pr_auc": round(average_precision_score(pte["phish"], sA), 4),
        "B1_heldout_tranco_bare_flagged": round(float((sB1 > 0.5).mean()), 4),
        "B2_heldout_tranco_with_paths_flagged": round(float((sB2 > 0.5).mean()), 4),
        "C_phish_vs_tranco_with_paths": {"pr_auc": round(average_precision_score(yC, sC), 4),
                                         "fpr_at_95_recall": round(fpr_at_recall(yC, sC), 4)},
        "hand_made": [f"{k}: {p:.2f}  {url}" for (k, url), p in zip(hand, hp)],
    }
    joblib.dump((m, cols), ROOT / "models" / f"url_model_v3_{name}.joblib")

print(json.dumps(all_res, indent=2))
(ROOT / "results" / "url_models_v3.json").write_text(json.dumps(all_res, indent=2))