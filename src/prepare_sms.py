"""Clean the SMS data, remove duplicates, and make train/val/test splits."""
import json
import re
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "sms" / "SMSSpamCollection"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)


def norm_key(text: str) -> str:
    """Key used only to detect duplicates: lowercase, collapse whitespace."""
    return re.sub(r"\s+", " ", text.lower().strip())


df = pd.read_csv(RAW_FILE, sep="\t", header=None, names=["label", "text"], encoding="utf-8")
df["y"] = (df["label"] == "spam").astype(int)
n_before = len(df)

df["key"] = df["text"].map(norm_key)

# Same text with different labels is ambiguous. Count it, then drop all copies.
label_counts = df.groupby("key")["y"].nunique()
conflicts = label_counts[label_counts > 1].index
n_conflict_rows = int(df["key"].isin(conflicts).sum())
df = df[~df["key"].isin(conflicts)]

df = df.drop_duplicates("key", keep="first")
n_after = len(df)

# 70 / 15 / 15 split, done AFTER deduplication so no message appears in two splits
train, temp = train_test_split(df, test_size=0.30, stratify=df["y"], random_state=42)
val, test = train_test_split(temp, test_size=0.50, stratify=temp["y"], random_state=42)

cols = ["text", "y"]
train[cols].to_csv(OUT / "sms_train.csv", index=False)
val[cols].to_csv(OUT / "sms_val.csv", index=False)
test[cols].to_csv(OUT / "sms_test.csv", index=False)

stats = {
    "rows_before_dedup": n_before,
    "rows_after_dedup": n_after,
    "duplicates_removed": n_before - n_after,
    "rows_with_conflicting_labels": n_conflict_rows,
    "train": len(train), "val": len(val), "test": len(test),
    "spam_share_test": round(float(test["y"].mean()), 3),
}
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "sms_split_stats.json").write_text(json.dumps(stats, indent=2))
print(json.dumps(stats, indent=2))