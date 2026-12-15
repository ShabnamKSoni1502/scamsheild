"""Sanity checks on the URL model: which features carry the signal, and does it
generalise beyond PhiUSIIL? (Tranco benign domains + hand-written scam-style URLs)"""
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import average_precision_score

sys.path.insert(0, str(Path(__file__).parent))
from url_features import url_features

ROOT = Path(__file__).resolve().parents[1]
m, cols = joblib.load(ROOT / "models" / "url_model.joblib")


def feats(urls):
    return pd.DataFrame([url_features(x) for x in urls])


# ---- 1. Which single features separate PhiUSIIL on their own? ----
u = pd.read_csv(ROOT / "data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv", usecols=["URL", "label"])
u = u.drop_duplicates("URL").sample(40000, random_state=0)
F = feats(u["URL"])
y = 1 - u["label"].values  # 1 = phishing
rows = []
for c in F.columns:
    a = average_precision_score(y, F[c])
    b = average_precision_score(y, -F[c])
    rows.append((c, round(max(a, b), 3)))
print("Single-feature PR-AUC (phishing share is about 0.43 here, so ~0.43 = useless):")
for c, v in sorted(rows, key=lambda t: -t[1])[:8]:
    print(f"  {c:16s} {v}")

# ---- 2. Benign URLs from outside PhiUSIIL (Tranco top domains) ----
t = pd.read_csv(ROOT / "data/raw/tranco/top-1m.csv", header=None, names=["rank", "domain"]).head(5000)
for label, urls in [("https://domain", ["https://" + d for d in t["domain"]]),
                    ("http://www.domain", ["http://www." + d for d in t["domain"]])]:
    p = m.predict_proba(feats(urls)[cols])[:, 1]
    print(f"\nTranco top-5000 as {label}: flagged as phishing (p>0.5): {(p > 0.5).mean():.3f}")

# ---- 3. Hand-written scam-style URLs (synthetic, not real sites) ----
tests = [
    "https://www.google.com",
    "https://sbi-kyc-update.example-secure.com/login",
    "http://192.168.10.5/hdfc/verify-account",
    "https://paytm-refund-claim.in/offer?id=88231&ref=sms",
    "https://bit.ly/3xYz12",
    "https://www.amazon.in/gp/help/customer/display.html?nodeId=201",
    "https://accounts.google.com/signin/v2/identifier?service=mail",
    "http://xn--pytm-5na.com/kyc",
]
print("\nHand-made examples (phishing probability):")
for url, pr in zip(tests, m.predict_proba(feats(tests)[cols])[:, 1]):
    print(f"  {pr:.2f}  {url}")