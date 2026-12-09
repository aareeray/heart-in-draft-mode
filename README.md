# Heart in Draft Mode — Letters by Ayaan

Official static editorial blog for **Heart in Draft Mode** (`https://heartindraftmode.me`) by **Ayaan** (Kolkata, India), featuring all 23 English, Bengali, and Hindi letters and philosophical essays.

## Structure
- `index.html` — Home page (hero, pinned letter, scrollable 23-letter 3D shelf, full archive)
- `about/index.html` — Author bio & links
- `sign-up/index.html` — Newsletter sign-up page
- `letters/<slug>/index.html` — All 23 individual letter pages
- `sitemap.xml`, `robots.txt`, `feed.xml` — SEO, crawler, and RSS feeds
- `build_heart_in_draft_mode.py` — Extractor & static site generator
- `server.py` & `start.bat` — Local preview server (`http://127.0.0.1:3030/`)
- `vercel.json` & `api/forms/subscribe.js` — Vercel deployment & subscribe endpoint
