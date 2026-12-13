"""Generate unique 1200x630 Google Discover & OpenGraph cover cards for every post."""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
POSTS_JSON = ROOT / "posts.json"
COVERS_DIR = ROOT / "images" / "covers"


def b64_file(rel_path: str, mime: str) -> str:
    p = ROOT / rel_path.lstrip("/")
    if not p.is_file():
        return ""
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 1200x630 cover cards for posts.")
    parser.add_argument("--force", action="store_true", help="Regenerate existing cover images.")
    args = parser.parse_args()

    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    posts = json.loads(POSTS_JSON.read_text(encoding="utf-8"))

    pending: list[tuple[int, dict, Path]] = []
    for idx, post in enumerate(posts):
        slug = str(post["slug"])
        out_path = COVERS_DIR / f"{slug}.jpg"
        if not args.force and out_path.is_file():
            continue
        pending.append((idx, post, out_path))

    if not pending:
        print(f"All {len(posts)} cover cards already exist in {COVERS_DIR} (pass --force to rebuild).")
        return

    # Inline local woff2 fonts so Chromium shapes Bengali conjuncts & Instrument Serif reliably
    font_css = f"""
    @font-face {{
      font-family: "Instrument Serif";
      src: url("{b64_file('fonts/gstatic/s/instrumentserif/v5/jizBRFtNs2ka5fXjeivQ4LroWlx-2zcZj1bIkNo.woff2', 'font/woff2')}") format("woff2");
      font-weight: 400;
      font-style: normal;
    }}
    @font-face {{
      font-family: "Newsreader";
      src: url("{b64_file('fonts/gstatic/s/newsreader/v26/cY9qfjOCX1hbuyalUrK49dLac06G1ZGsZBtoBCzBDXXD9JVF438weI_ACexEPjCggA.woff2', 'font/woff2')}") format("woff2");
      font-weight: 400;
      font-style: normal;
    }}
    @font-face {{
      font-family: "Tiro Bangla";
      src: url("{b64_file('fonts/google/gf_09_IFSgHe1Tm95E3O8b5i2V8PGo80Luuw.woff2', 'font/woff2')}") format("woff2");
      font-weight: 400;
      font-style: normal;
    }}
    @font-face {{
      font-family: "Noto Serif Bengali";
      src: url("{b64_file('fonts/google/gf_04_hYkhPvggTvnzO14VSXltirUdnnkt1pwmWrprmO7RjE0a5BtdKyg8JCJZ.woff2', 'font/woff2')}") format("woff2");
      font-weight: 400;
      font-style: normal;
    }}
    """

    base_backdrops = [
        "images/yN6FygPaHMelgtt9Kx2wQMPL80.jpg",
        "images/WmGiRA8t97CmsCcuUp0WbUEs7MM.jpg",
        "images/eWyjzI1r4KGRNWz51Icbljbiubw.jpg",
        "images/rpV1TWVKWKsNDBd4XwA43KDP38.jpg",
        "images/gh1B2kEvKbfcOglTeyCVos5Ahc.jpg",
        "images/IbAZH9kuCGTtejFwdvuMoZNU.jpg",
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)

        generated = 0
        for idx, post, out_path in pending:
            slug = str(post["slug"])
            raw_cover = str(post.get("cover", "")).split("?")[0].lstrip("/")
            if raw_cover.startswith("images/covers/"):
                raw_cover = base_backdrops[idx % len(base_backdrops)]
            if not (ROOT / raw_cover).is_file():
                raw_cover = base_backdrops[idx % len(base_backdrops)]

            mime = "image/png" if raw_cover.endswith(".png") else "image/jpeg"
            bg_uri = b64_file(raw_cover, mime)
            dark_mode = (idx % 2 == 0)

            title = str(post["title"])
            excerpt = str(post.get("excerpt") or post.get("description") or "")
            import re
            excerpt = re.sub(r"।(\s*।)+", "।", excerpt).strip()
            if len(excerpt) > 135:
                excerpt = excerpt[:132].rsplit(" ", 1)[0] + "…"
            title_len = len(title)
            title_size = 56 if title_len < 34 else (46 if title_len < 55 else 38)

            if dark_mode:
                card_html = f"""
                <div class="card dark">
                  <img class="bg" src="{bg_uri}" alt="" />
                  <div class="scrim"></div>
                  <div class="frame">
                    <div class="top">
                      <span class="badge">Nº {html_lib.escape(str(post['number']))} · {html_lib.escape(str(post['category']))}</span>
                      <span class="meta">{html_lib.escape(str(post['date_long']))} · {post['read_min']} MIN READ</span>
                    </div>
                    <div class="mid">
                      <h1 style="font-size:{title_size}px">{html_lib.escape(title)}</h1>
                      <p class="sub">{html_lib.escape(excerpt)}</p>
                    </div>
                    <div class="bot">
                      <span class="brand">Heart in Draft Mode</span>
                      <span class="author">By Ayaan · Kolkata · heartindraftmode.me</span>
                    </div>
                  </div>
                </div>
                """
            else:
                card_html = f"""
                <div class="card light">
                  <div class="left">
                    <div class="top">
                      <span class="badge-light">Nº {html_lib.escape(str(post['number']))} · {html_lib.escape(str(post['category']))}</span>
                    </div>
                    <div class="mid">
                      <h1 style="font-size:{title_size}px">{html_lib.escape(title)}</h1>
                      <p class="sub-light">{html_lib.escape(excerpt)}</p>
                    </div>
                    <div class="bot">
                      <span class="brand-light">Heart in Draft Mode</span>
                      <span class="author-light">Ayaan · {post['read_min']} min · heartindraftmode.me</span>
                    </div>
                  </div>
                  <div class="right">
                    <img src="{bg_uri}" alt="" />
                  </div>
                </div>
                """

            html_doc = f"""<!doctype html>
            <html><head><meta charset="utf-8"><style>
              {font_css}
              * {{ box-sizing: border-box; margin: 0; padding: 0; }}
              body {{ width: 1200px; height: 630px; overflow: hidden; background: #161412; }}
              .card {{ position: relative; width: 1200px; height: 630px; overflow: hidden; }}
              .dark .bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: saturate(0.85) contrast(1.05); }}
              .dark .scrim {{ position: absolute; inset: 0; background: linear-gradient(135deg, rgba(20,17,15,0.91) 0%, rgba(22,20,18,0.74) 55%, rgba(56,24,14,0.84) 100%); }}
              .dark .frame {{ position: relative; z-index: 2; margin: 28px; width: 1144px; height: 574px; border: 1px solid rgba(251,247,243,0.24); padding: 42px 52px; display: flex; flex-direction: column; justify-content: space-between; }}
              .top {{ display: flex; justify-content: space-between; align-items: center; font-family: system-ui, sans-serif; font-size: 15px; letter-spacing: 0.16em; text-transform: uppercase; }}
              .badge {{ color: #ff7a4d; font-weight: 700; }}
              .meta {{ color: rgba(251,247,243,0.72); }}
              .mid {{ max-width: 960px; }}
              .dark h1 {{ font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif; font-weight: 400; line-height: 1.2; color: #FBF7F3; margin-bottom: 20px; }}
              .sub {{ font-family: "Newsreader", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif; font-size: 23px; line-height: 1.5; color: rgba(251,247,243,0.82); }}
              .bot {{ display: flex; justify-content: space-between; align-items: baseline; border-top: 1px solid rgba(251,247,243,0.18); padding-top: 20px; }}
              .brand {{ font-family: "Instrument Serif", Georgia, serif; font-size: 28px; color: #FBF7F3; }}
              .author {{ font-family: system-ui, sans-serif; font-size: 14px; letter-spacing: 0.12em; text-transform: uppercase; color: rgba(251,247,243,0.72); }}
              .light {{ display: flex; background: #F6EFE6; padding: 28px; gap: 28px; }}
              .light .left {{ flex: 1; border: 1px solid rgba(22,20,18,0.15); background: #FBF7F3; padding: 38px 42px; display: flex; flex-direction: column; justify-content: space-between; }}
              .light .right {{ width: 410px; height: 574px; border-radius: 4px; overflow: hidden; border: 1px solid rgba(22,20,18,0.14); }}
              .light .right img {{ width: 100%; height: 100%; object-fit: cover; }}
              .badge-light {{ color: #e8501c; font-family: system-ui, sans-serif; font-size: 14px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; }}
              .light h1 {{ font-family: "Instrument Serif", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif; font-weight: 400; line-height: 1.22; color: #161412; margin-bottom: 18px; }}
              .sub-light {{ font-family: "Newsreader", "Tiro Bangla", "Noto Serif Bengali", Georgia, serif; font-size: 20px; line-height: 1.52; color: rgba(22,20,18,0.74); }}
              .light .bot {{ border-top: 1px solid rgba(22,20,18,0.14); }}
              .brand-light {{ font-family: "Instrument Serif", Georgia, serif; font-size: 25px; color: #161412; }}
              .author-light {{ font-family: system-ui, sans-serif; font-size: 13px; letter-spacing: 0.1em; text-transform: uppercase; color: rgba(22,20,18,0.62); }}
            </style></head><body>{card_html}</body></html>"""

            page.set_content(html_doc, wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.screenshot(path=str(out_path), type="jpeg", quality=88)
            generated += 1

        browser.close()
    print(f"Generated {generated} unique 1200x630 Discover cover cards in {COVERS_DIR}")


if __name__ == "__main__":
    main()
