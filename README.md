# portfolio

Source for [vityasy.me](https://vityasy.me): a single hand-written HTML and CSS
page with zero JavaScript, zero web fonts, zero trackers, and zero third-party
runtime requests. Full-width white-only minimal HTML (`color-scheme: only
light`), built to `dist/` and deployed to Cloudflare Pages via Wrangler.

## Architecture

```mermaid
flowchart LR
  SRC["HTML, CSS, assets, _headers, robots.txt, sitemap.xml"] --> BUILD["make build (LAST_UPDATED & ASSET_VERSION)"]
  BUILD --> DIST["dist/"]
  CV["vityasyyy/curriculum-vitae"] -->|make cv -> dist/cv.pdf| DIST
  DIST --> GATE["make validate + make lighthouse"]
  GATE --> CF["Cloudflare Pages (vityasy.me)"]
```

## Local commands

| Command | What it does |
|---|---|
| `make build` | Builds `dist/`, injects `LAST_UPDATED` and `ASSET_VERSION` from git, copies a root `cv.pdf` when present. |
| `make cv` | Downloads the current CV PDF from [vityasyyy/curriculum-vitae](https://github.com/vityasyyy/curriculum-vitae) to `dist/cv.pdf` (gitignored). |
| `make dev` | Builds and serves `dist/` at `http://localhost:8000`. |
| `make validate` | Runs `html-validate` on source HTML and [`tools/check-links.py`](tools/check-links.py) on `dist/` (requires `make build` and `make cv`). |
| `make lighthouse` | Runs Lighthouse CI against `dist/` with the strict mobile budgets in [`lighthouserc.json`](lighthouserc.json). |

## Repository layout

| Path | Purpose |
|---|---|
| [`index.html`](index.html), [`404.html`](404.html), [`styles.css`](styles.css) | Site markup and styles |
| [`robots.txt`](robots.txt), [`sitemap.xml`](sitemap.xml) | Crawler directives and canonical URL map |
| [`_headers`](_headers) | Cloudflare Pages CSP, HSTS, and cache headers |
| [`assets/`](assets) | Favicon SVG/PNG and `1200×630` Open Graph card |
| [`tools/`](tools) | Link/policy validator and local OG/favicon render sources (not deployed) |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml), [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) | PR validation and production deploy pipelines |

## Design & SEO

- **Typography:** system sans (`system-ui`, `-apple-system`, `BlinkMacSystemFont`, `"Segoe UI"`, `Helvetica`, `Arial`, `sans-serif`) for name, intro, status, nav, and prose; system monospace (`ui-monospace`, `SFMono-Regular`, `Menlo`, `Monaco`, `Consolas`, `"Liberation Mono"`, `monospace`) for section headings (`h2`), entry titles (`h3`), dates, subtitles, tech stacks, labels, and footer.
- **Palette (`color-scheme: only light`):** `#ffffff` page, `#000000` ink and full-width `1px` rules, `#444444` metadata, `#d4d4d4` / `#e5e5e5` row hairlines, `#0000ee` links, `#551a8b` visited, `#0022aa` on `#e8efff` hover/focus, `#d6e4ff` selection.
- **Layout:** full-width left-aligned page (`24px 32px 48px` desktop, `16px 18px 32px` mobile), CV section order (About → Education → Experience → Projects → Toolbox → Contact), native bulleted `<nav>`, `80ch` prose cap, and print stylesheet.
- **SEO & social:** canonical URL, `robots` index/follow, Open Graph + Twitter large-image card, `rel="me"` identity links, HTML Microdata (`schema.org/Person`, zero `<script>`), and `?v={{ASSET_VERSION}}` cache-busting on CSS, favicons, and OG image.

## Deployment & CV sync

[`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) builds, downloads
the CV, validates, runs Lighthouse CI (median of 3 runs with
[`lighthouserc.ci.json`](lighthouserc.ci.json)), and uploads `dist/` to
Cloudflare Pages (`wrangler pages deploy dist --project-name=vityasy-me
--branch=main`). It triggers on push to `main`, manual dispatch, daily schedule
(`20:00 UTC`), and `repository_dispatch` of type `cv-updated` sent by
[vityasyyy/curriculum-vitae](https://github.com/vityasyyy/curriculum-vitae).

- Required secrets in this repo: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
- Cross-repo CV sync token: fine-grained PAT scoped to `vityasyyy/portfolio` (`Contents: read/write`, `Metadata: read`), stored as `CV_DISPATCH_TOKEN` in `vityasyyy/curriculum-vitae`.

## Security

[`_headers`](_headers) enforces `default-src 'none'` with same-origin styles,
fonts, images, manifest, and fetches (`connect-src 'self'`, required so
Lighthouse's `robots.txt` audit passes under CSP), apex-only HSTS
(`max-age=31536000`), `X-Content-Type-Options: nosniff`, `X-Frame-Options:
DENY`, strict referrer policy, and restrictive permissions policy.

Keep these Cloudflare zone settings **off** so Cloudflare does not inject
scripts or rewrite `mailto:` / `robots.txt` and break CSP or Lighthouse:
- Email Address Obfuscation
- Web Analytics auto-install
- Managed `robots.txt` / Bot Preference Sync

## Regenerating assets

After editing [`tools/og.html`](tools/og.html) or
[`assets/favicon-2026.svg`](assets/favicon-2026.svg):

```sh
python3 -m http.server 8000 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=2000 \
  --force-device-scale-factor=1 --screenshot=assets/og-2026.png \
  --window-size=1200,630 http://127.0.0.1:8000/tools/og.html
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=2000 \
  --force-device-scale-factor=1 --screenshot=/tmp/favicon-256.png \
  --window-size=256,256 http://127.0.0.1:8000/tools/favicon.html
sips -z 32 32 /tmp/favicon-256.png --out assets/favicon-32-2026.png
```
