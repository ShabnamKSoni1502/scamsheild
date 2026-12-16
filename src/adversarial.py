"""Adversarial tests: obfuscate the scam messages in the frozen India test set and measure recall
with and without normalisation. (Attacks are written by me; real attackers will vary.)"""
import json
import re
import sys
from pathlib import Path

import joblib
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from normalize import normalize

ROOT = Path(__file__).resolve().parents[1]
vecs, clf = joblib.load(ROOT / "models" / "sms_model_v2.joblib")
test = pd.read_csv(ROOT / "tests" / "india_test.csv", encoding="utf-8")
scams = test[test.label == 1]["text"].tolist()
genuine = test[test.label == 0]["text"].tolist()


def score(texts):
    return clf.predict_proba(vecs[0].transform(list(texts)))[:, 1]


KEY = ["kyc", "otp", "blocked", "block", "account", "verify", "refund", "claim", "update",
       "click", "link", "urgent", "winner", "bank", "loan", "prize", "pan", "aadhaar", "upi", "pin"]
KEY_RE = re.compile(r"\b(" + "|".join(KEY) + r")\b", re.I)
CYR = {"a": "\u0430", "e": "\u0435", "o": "\u043e", "p": "\u0440", "c": "\u0441",
       "x": "\u0445", "y": "\u0443", "i": "\u0456"}

attacks = { 
        "links and phone numbers removed": lambda t: re.sub(
        r"\s+", " ",
        re.sub(r"https?://\S+|\b\d{2}X{8}\b|\b\d{5,}\b", "", t)).strip(),
    "links removed + look-alike letters": lambda t: "".join(
        CYR.get(c, c) for c in re.sub(r"https?://\S+|\b\d{2}X{8}\b", "", t)),
    "clean (no attack)": lambda t: t,
    "look-alike letters (Cyrillic)": lambda t: "".join(CYR.get(c, c) for c in t),
    "spaced keywords (K Y C)": lambda t: KEY_RE.sub(lambda m: " ".join(m.group(0)), t),
    "zero-width characters in keywords": lambda t: KEY_RE.sub(lambda m: "\u200b".join(m.group(0)), t),
    "digit swaps (0 for o, 1 for i, 3 for e)": lambda t: KEY_RE.sub(
        lambda m: m.group(0).replace("o", "0").replace("i", "1").replace("e", "3"), t),
}

res = {}
for name, fn in attacks.items():
    attacked = [fn(t) for t in scams]
    res[name] = {
        "recall_no_normalisation": round(float((score(attacked) >= 0.5).mean()), 3),
        "recall_with_normalisation": round(float((score([normalize(t) for t in attacked]) >= 0.5).mean()), 3),
    }

res["genuine_false_positive_rate"] = {
    "raw": round(float((score(genuine) >= 0.5).mean()), 3),
    "after_normalisation": round(float((score([normalize(t) for t in genuine]) >= 0.5).mean()), 3),
}
print(json.dumps(res, indent=2))
(ROOT / "results" / "adversarial.json").write_text(json.dumps(res, indent=2), encoding="utf-8")