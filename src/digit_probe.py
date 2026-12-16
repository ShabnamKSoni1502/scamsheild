"""Probe: does the UCI-trained model treat digits/amounts as spam?"""
from pathlib import Path

import joblib
from scipy.sparse import hstack

ROOT = Path(__file__).resolve().parents[1]
vecs, clf = joblib.load(ROOT / "models" / "sms_model.joblib")

pairs = [
    ("Your account balance is available in the app.",
     "Your account balance is Rs 12,105.30 as of 15-Dec-26."),
    ("Money was credited to your account. Thank you.",
     "Rs 25,000.00 credited to A/c XX4821 on 10-Dec-26."),
    ("Your order has been shipped and will arrive soon.",
     "Your order #4512 has been shipped and will arrive by 18-Dec."),
    ("Your verification code is ready. Do not share it with anyone.",
     "Your verification code is 889120. Do not share it with anyone."),
]
for a, b in pairs:
    s = clf.predict_proba(hstack([v.transform([a, b]) for v in vecs]).tocsr())[:, 1]
    print(f"no digits {s[0]:.2f}  |  with digits {s[1]:.2f}")
    print("   ", a, "\n   ", b)