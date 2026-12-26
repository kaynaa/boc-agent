"""Download three Bank of Canada Monetary Policy Reports (about 5.5 MB in total)."""
from pathlib import Path

import requests

BASE = "https://www.bankofcanada.ca/wp-content/uploads"
URLS = [
    f"{BASE}/2026/04/mpr-2026-04-29.pdf",
    f"{BASE}/2026/06/mpr-2026-07-15.pdf",
    f"{BASE}/2026/10/mpr-2026-10-28.pdf",
]
FOLDER = Path(__file__).parent / "reports"

if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    for url in URLS:
        target = FOLDER / url.rsplit("/", 1)[1]
        if target.exists():
            print("already have", target.name)
            continue
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        target.write_bytes(response.content)
        print("saved", target.name)
