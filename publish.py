"""One-command publisher for Heart in Draft Mode.

Runs after adding or editing any markdown letter:
  1. Build static pages, hubs, sitemap, feed, and posts.json
  2. Render any missing 1200x630 Google Discover cover cards (--force-covers to rebuild all)
  3. Rebuild so new cover cards wire into og:image, JSON-LD, and sitemap.xml
  4. Commit & push changes to GitHub (origin/main)
  5. Deploy to production on Vercel (--prod --yes)
  6. Ping IndexNow so Bing / Yandex / DuckDuckGo index updates immediately
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_step(label: str, cmd: list[str] | str, shell: bool = False) -> None:
    print(f"\n==> {label}")
    res = subprocess.run(cmd, cwd=str(ROOT), shell=shell)
    if res.returncode != 0:
        raise SystemExit(f"Step failed ({res.returncode}): {label}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build, generate covers, deploy, and index Heart in Draft Mode.")
    parser.add_argument("-m", "--message", default="", help="Custom git commit message.")
    parser.add_argument("--force-covers", action="store_true", help="Regenerate every 1200x630 cover card.")
    parser.add_argument("--skip-deploy", action="store_true", help="Run local build + cover generation only.")
    args = parser.parse_args()

    py = sys.executable

    run_step("1/6 Building static site and feeds (pass 1)", [py, "build_heart_in_draft_mode.py"])

    cover_cmd = [py, "generate_covers.py"]
    if args.force_covers:
        cover_cmd.append("--force")
    run_step("2/6 Rendering missing 1200x630 cover cards", cover_cmd)

    run_step("3/6 Rebuilding HTML & sitemap with cover cards (pass 2)", [py, "build_heart_in_draft_mode.py"])

    posts_path = ROOT / "posts.json"
    posts_count = len(json.loads(posts_path.read_text(encoding="utf-8"))) if posts_path.is_file() else 0

    if args.skip_deploy:
        print(f"\nLocal build complete ({posts_count} posts). Skipping Git, Vercel, and IndexNow (--skip-deploy).")
        return

    run_step("4/6 Staging changes in Git", ["git", "add", "-A"])
    diff_check = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(ROOT))
    if diff_check.returncode != 0:
        commit_msg = args.message.strip() or f"publish: rebuild site, covers and sitemap ({posts_count} posts)"
        run_step("4b/6 Committing changes", ["git", "commit", "-m", commit_msg])
    else:
        print("No new file changes to commit.")

    run_step("4c/6 Pushing to origin main", ["git", "push", "origin", "main"])
    run_step("5/6 Deploying production build to Vercel", "vercel --prod --yes", shell=True)
    run_step("6/6 Submitting updated sitemap URLs to IndexNow", [py, "submit_indexnow.py"])

    print(f"\nPublished {posts_count} posts live to https://heartindraftmode.me")


if __name__ == "__main__":
    main()
