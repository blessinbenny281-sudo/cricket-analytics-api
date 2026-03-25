"""
setup_data.py
=============
Downloads free, open-licensed ball-by-ball data from Cricsheet.org
Run this ONCE before starting the API.

Usage:
    python setup_data.py
"""

import requests
import zipfile
import io
import os
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# Cricsheet CSV download URLs (100% free, CC BY 4.0 license)
DOWNLOADS = {
    "t20_bbb":     "https://cricsheet.org/downloads/t20s_male_csv2.zip",
    "t20_matches": "https://cricsheet.org/downloads/t20s_male_csv2.zip",
    "odi_bbb":     "https://cricsheet.org/downloads/odis_male_csv2.zip",
    "odi_matches": "https://cricsheet.org/downloads/odis_male_csv2.zip",
    "test_bbb":    "https://cricsheet.org/downloads/tests_male_csv2.zip",
    "ipl_bbb":     "https://cricsheet.org/downloads/ipl_male_csv2.zip",
    "ipl_matches": "https://cricsheet.org/downloads/ipl_male_csv2.zip",
}

def download_and_extract(url: str, label: str):
    print(f"  Downloading {label}...")
    r = requests.get(url, timeout=60)
    r.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        names = z.namelist()

        # ball-by-ball data — large file named like "all_matches.csv" or similar
        bbb_files = [n for n in names if n.endswith(".csv") and "match" not in n.lower()]
        match_files = [n for n in names if "match" in n.lower() and n.endswith(".csv")]

        for fn in bbb_files[:1]:  # just first bbb file (all_matches)
            fmt = label.split("_")[0]
            out = DATA_DIR / f"{fmt}_bbb.csv"
            if not out.exists():
                print(f"    Extracting {fn} → {out}")
                out.write_bytes(z.read(fn))

        for fn in match_files[:1]:
            fmt = label.split("_")[0]
            out = DATA_DIR / f"{fmt}_matches.csv"
            if not out.exists():
                print(f"    Extracting {fn} → {out}")
                out.write_bytes(z.read(fn))


def main():
    print("🏏 Cricket Analytics API — Data Setup")
    print("Data source: cricsheet.org (CC BY 4.0 — 100% legal)\n")

    done_urls = set()
    for label, url in DOWNLOADS.items():
        if url in done_urls:
            continue
        done_urls.add(url)
        fmt = label.split("_")[0]
        bbb_out = DATA_DIR / f"{fmt}_bbb.csv"
        matches_out = DATA_DIR / f"{fmt}_matches.csv"

        if bbb_out.exists() and matches_out.exists():
            print(f"  ✅ {fmt} data already exists, skipping.")
            continue

        try:
            download_and_extract(url, label)
            print(f"  ✅ {fmt} done")
        except Exception as e:
            print(f"  ❌ Failed for {label}: {e}")

    print("\n✅ Setup complete! Now run: uvicorn main:app --reload")


if __name__ == "__main__":
    main()
