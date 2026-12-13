"""Local preview server for Heart in Draft Mode — letters by Ayaan."""

from __future__ import annotations

import hashlib
import http.server
import json
import mimetypes
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path

PORT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 3030
ROOT_DIR = Path(__file__).resolve().parent

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("image/png", ".png")
mimetypes.add_type("image/jpeg", ".jpg")
mimetypes.add_type("image/gif", ".gif")
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/woff", ".woff")
mimetypes.add_type("application/json", ".json")
mimetypes.add_type("application/xml", ".xml")
mimetypes.add_type("text/plain", ".txt")


def load_variants_manifest() -> dict[str, str]:
    manifest_path = ROOT_DIR / "images" / "variants_manifest.json"
    if manifest_path.is_file():
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


VARIANTS_MANIFEST = load_variants_manifest()
BOT_UA_RE = re.compile(
    r"bot|crawl|spider|slurp|mediapartners|adsbot|bingpreview|facebookexternalhit|facebot|"
    r"whatsapp|telegram|twitterbot|linkedinbot|discordbot|slackbot|vkshare|applebot|yandex|"
    r"baidu|duckduck|sogou|exabot|ia_archiver|semrush|ahrefs|mj12bot|dotbot|petalbot|"
    r"bytespider|gptbot|oai-searchbot|chatgpt-user|claudebot|anthropic|perplexitybot|ccbot|"
    r"headless|phantomjs|playwright|puppeteer|selenium|webdriver|cypress|nightmare|htmlunit|"
    r"curl|wget|python|urllib|requests|httpx|aiohttp|scrapy|node-fetch|undici|axios|"
    r"got/|go-http-client|java/|okhttp|ruby|perl|php|postman|insomnia|httpie|uptimerobot|"
    r"pingdom|statuscake|datadog|newrelic|site24x7|lighthouse|pagespeed|gtmetrix",
    re.I,
)
VALID_EVENTS = {"pointermove", "pointerdown", "touchstart", "keydown", "wheel", "scroll"}
VISITORS_FILE = ROOT_DIR / "visitors.json"
VISITORS_LOCK = threading.Lock()


def read_local_visitors() -> list[str]:
    if not VISITORS_FILE.is_file():
        return []
    try:
        data = json.loads(VISITORS_FILE.read_text(encoding="utf-8"))
        return data.get("ids", []) if isinstance(data, dict) else []
    except Exception:
        return []


def write_local_visitors(ids: list[str]) -> None:
    VISITORS_FILE.write_text(json.dumps({"ids": ids}, indent=2), encoding="utf-8")


def canonical_query(query: str) -> str:
    if not query:
        return ""
    pairs = urllib.parse.parse_qsl(query, keep_blank_values=True)
    pairs.sort()
    return urllib.parse.urlencode(pairs)


class HeartInDraftHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/visitors":
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length > 0 else b""
            try:
                data = json.loads(body.decode("utf-8", "replace")) if body else {}
            except Exception:
                data = {}
            ua = str(self.headers.get("User-Agent") or "").strip()
            lang = str(self.headers.get("Accept-Language") or "").strip()
            is_human = (
                len(ua) >= 16
                and not BOT_UA_RE.search(ua)
                and bool(lang)
                and data.get("webdriver") is False
                and float(data.get("sw") or 0) >= 200
                and float(data.get("sh") or 0) >= 200
                and isinstance(data.get("langs"), list)
                and len(data.get("langs")) > 0
                and str(data.get("eventType") or "") in VALID_EVENTS
                and 80 <= float(data.get("dt") or 0) < 86400000
            )
            counted = False
            with VISITORS_LOCK:
                ids = read_local_visitors()
                if is_human:
                    ip = str(self.headers.get("X-Real-IP") or self.client_address[0])
                    vid = hashlib.sha256(f"hidm-v1:{ip}|{ua[:40]}".encode("utf-8")).hexdigest()[:24]
                    if vid not in ids:
                        ids.append(vid)
                        write_local_visitors(ids)
                        counted = True
                count = len(ids)
            resp = json.dumps({"ok": True, "counted": counted, "count": count}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)
            return
        if parsed.path.startswith("/_api/forms/"):
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length > 0 else b""
            log_file = ROOT_DIR / "submissions.jsonl"
            raw_body = body.decode("utf-8", "replace")
            try:
                parsed_json = json.loads(raw_body)
            except Exception:
                parsed_json = {"raw": raw_body}
            entry = {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "path": parsed.path,
                "data": parsed_json,
            }
            with log_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            resp = json.dumps({"ok": True, "email": parsed_json.get("email", "")}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)
            return
        self.send_error(404, "Endpoint not found")

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path_only = urllib.parse.unquote(parsed.path)

        if path_only == "/api/visitors":
            with VISITORS_LOCK:
                count = len(read_local_visitors())
            resp = json.dumps({"ok": True, "count": count}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)
            return

        if path_only.startswith("/images/") and parsed.query:
            key = f"{path_only}?{canonical_query(parsed.query)}"
            variant_rel = VARIANTS_MANIFEST.get(key)
            if variant_rel and (ROOT_DIR / variant_rel).is_file():
                self.path = "/" + variant_rel
                return super().do_GET()

        # Map legacy /en/* routes to root routes
        if path_only in ("/en", "/en/", "/en/posts", "/en/posts/"):
            path_only = "/"
        elif path_only.startswith("/en/posts/"):
            parts = [p for p in path_only.split("/") if p]
            slug = parts[-1].removesuffix(".html") if len(parts) >= 3 else ""
            if slug == "bengali":
                slug = "architecture-of-intimacy-bengali"
            path_only = f"/letters/{slug}" if slug else "/"
        elif path_only.startswith("/en/"):
            path_only = path_only[3:]

        rel = path_only.lstrip("/")
        candidate = ROOT_DIR / rel
        if path_only in ("", "/"):
            self.path = "/index.html"
        elif candidate.is_dir() and (candidate / "index.html").is_file():
            self.path = "/" + rel.rstrip("/") + "/index.html"
        elif not candidate.exists() and not os.path.splitext(path_only)[1]:
            html_sub = ROOT_DIR / rel.rstrip("/") / "index.html"
            if html_sub.is_file():
                self.path = "/" + rel.rstrip("/") + "/index.html"
            else:
                self.path = "/index.html"

        return super().do_GET()


class ThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


def main() -> None:
    no_open = "--no-open" in sys.argv
    httpd = None
    actual_port = PORT
    for candidate_port in range(PORT, PORT + 50):
        try:
            httpd = ThreadingTCPServer(("127.0.0.1", candidate_port), HeartInDraftHandler)
            actual_port = candidate_port
            break
        except OSError:
            continue
    if httpd is None:
        raise RuntimeError(f"No free port found in range {PORT}-{PORT + 49}")

    with httpd:
        url = f"http://127.0.0.1:{actual_port}/"
        print("==================================================")
        print("  Heart in Draft Mode — letters by Ayaan")
        print(f"  Server running at: {url}")
        print("  Press Ctrl+C to stop.")
        print("==================================================")
        if not no_open:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


if __name__ == "__main__":
    main()
