"""Write the top 10,000 Tranco domains to assets/tranco_top10k.txt (small file, safe to commit)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
t = pd.read_csv(ROOT / "data" / "raw" / "tranco" / "top-1m.csv", header=None, names=["rank", "domain"]).head(10000)
out = ROOT / "assets"
out.mkdir(exist_ok=True)
(out / "tranco_top10k.txt").write_text("\n".join(t["domain"].astype(str).str.lower()), encoding="utf-8")
print(f"wrote {len(t)} domains to {out / 'tranco_top10k.txt'}")