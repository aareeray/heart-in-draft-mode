"""Submit all live sitemap URLs to Bing / DuckDuckGo / Yandex via IndexNow."""

from __future__ import annotations

import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_HOST = "heartindraftmode.me"
INDEXNOW_KEY = "a7e8501c9b4f2d3e8c1a6f40b5d9e217"


def main() -> None:
    sitemap = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    urls = [el.text for el in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if el.text]
    payload = json.dumps(
        {
            "host": SITE_HOST,
            "key": INDEXNOW_KEY,
            "keyLocation": f"https://{SITE_HOST}/{INDEXNOW_KEY}.txt",
            "urlList": urls,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", "ignore")
        print(f"IndexNow submitted {len(urls)} URLs -> HTTP {resp.status} {body}")


if __name__ == "__main__":
    main()
