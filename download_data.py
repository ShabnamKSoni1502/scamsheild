"""Download the datasets used by ScamShield into data/raw/."""
import io
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

SOURCES = {
    "sms": "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip",
    "phiusiil": "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip",
    "tranco": "https://tranco-list.eu/top-1m.csv.zip",
}


def download_and_unzip(name: str, url: str) -> None:
    out = RAW / name
    if out.exists() and any(out.iterdir()):
        print(f"[skip] {name} already downloaded")
        return
    out.mkdir(parents=True, exist_ok=True)
    print(f"[get ] {name} <- {url}")
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        z.extractall(out)
    print(f"[ok  ] {name}: {[p.name for p in out.iterdir()]}")


if __name__ == "__main__":
    for name, url in SOURCES.items():
        try:
            download_and_unzip(name, url)
        except Exception as e:
            print(f"[FAIL] {name}: {e}\n       Download it manually from the website and unzip into data/raw/{name}/")