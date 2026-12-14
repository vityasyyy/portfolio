# portfolio

Source for https://vityasy.me: a single hand-written HTML and CSS page with
zero JavaScript, zero web fonts, zero trackers, and zero third-party runtime
requests. The visual direction is full-width white-only minimal HTML:
left-aligned layout on `#ffffff`, full-width `1px` black rules, native bulleted
section nav, system sans prose with system monospace headings and metadata,
raw `#0000ee` links with subtle `#e8efff` hover/focus highlight, and
`color-scheme: only light`. Built to `dist/` and deployed to Cloudflare Pages
with Wrangler.

## Local commands

| Command | What it does |
|---|---|
| `make build` | Builds `dist/`; injects `LAST_UPDATED` and `ASSET_VERSION` from git; copies a root `cv.pdf` when present. |
| `make cv` | Downloads the current CV from the curriculum-vitae repo to `dist/cv.pdf`. The PDF is never committed. |
| `make dev` | Builds, then serves `dist/` at http://localhost:8000. |
| `make validate` | Runs `html-validate` on the source pages, then checks `dist/` local links, fragments, HTML asset references, scripts, inline styles, and placeholders. Requires a build and `dist/cv.pdf`. |
| `make lighthouse` | Runs Lighthouse CI against `dist/` with the budgets in `lighthouserc.json`. |

`make validate` expects `make build` and `make cv` first. In CI the CV is
downloaded after the build and before validation.

## Layout

- `index.html`, `404.html`, `styles.css`: the site.
- `assets/favicon-2026.svg`, `assets/favicon-32-2026.png`, `assets/og-2026.png`: icons and social card.
- `tools/og.html`: source for the 1200×630 OG card. Not deployed.
- `tools/favicon.html`: 256px render source for the 32px favicon. Not deployed.
- `tools/check-links.py`: dependency-free link and policy checker used by `make validate`.
- `_headers`: CSP and cache headers, applied by Cloudflare Pages.
- `dist/`: build output. Gitignored.

## Design

### Type

Two system font stacks, zero font downloads:

- **Sans** — `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif` for the name, intro, status, nav, and body prose.
- **Mono** — `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace` for section headings (`h2`), entry titles (`h3`), dates, subtitles, tech stacks, labels, and footer metadata.

### Palette

White-only palette (`color-scheme: only light`):

| Value | Use |
|---|---|
| `#ffffff` | Page background |
| `#000000` | Text and full-width `1px` section rules |
| `#444444` | Metadata, dates, and labels |
| `#d4d4d4` / `#e5e5e5` | Entry and key-value hairlines |
| `#0000ee` | Links |
| `#551a8b` | Visited links |
| `#0022aa` / `#e8efff` | Link hover & focus highlight |
| `#d6e4ff` | Text selection highlight |

### Layout

Full-width left-aligned page (`24px 32px 48px` desktop padding, `16px 18px 32px`
mobile) following the CV order: About → Education → Experience → Projects →
Toolbox → Contact. The header stacks the name, role, `[Projects] [Download CV]
[Email me]` links, intro, and status above a native bulleted `<nav>` list.
Full-width `1px` black rules separate sections; prose is capped at `80ch` for
readability. Contact carries Spotify and Letterboxd. `/styles.css` is
cache-busted via `?v={{ASSET_VERSION}}` on each build.

## Deploy

`.github/workflows/deploy.yml` deploys on:

- push to `main`;
- manual `workflow_dispatch`;
- daily `schedule` at 20:00 UTC (03:00 WIB);
- `repository_dispatch` of type `cv-updated`.

The workflow builds, runs `make cv` to download
`Muhammad_Argya_Vityasy_CV.pdf` from `vityasyyy/curriculum-vitae`, validates,
runs Lighthouse CI, then uploads `dist/` with
`wrangler pages deploy dist --project-name=vityasy-me --branch=main`. There is no
Cloudflare Pages Git integration. A manual dispatch deploys `main`; the job is skipped
on other refs. The Lighthouse step sets `LIGHTHOUSE_CONFIG=lighthouserc.ci.json`
so the deploy check uses native throttling on the shared runner; local
`make lighthouse` keeps the strict mobile config. CI collects three runs and
asserts the median, so one shared-runner TBT spike does not fail a deploy;
the budgets are unchanged.

Secrets required in this repository: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
The CV repo sends the `cv-updated` dispatch with its own cross-repo token
(`CV_DISPATCH_TOKEN`); this workflow needs no PAT. See [CV sync](#cv-sync).

## CV sync

Instant sync is configured: the CV repo builds and commits
`Muhammad_Argya_Vityasy_CV.pdf` on push, then dispatches `cv-updated` to this
repository. `deploy.yml` already listens for `repository_dispatch` of that type,
so a CV change deploys the site without a manual run. A test dispatch started
deploy run [47258828321](https://github.com/vityasyyy/portfolio/actions/runs/47258828321).

The token is a fine-grained PAT scoped to `vityasyyy/portfolio` with **Contents
read/write** and **Metadata read**, stored as `CV_DISPATCH_TOKEN` in the
`vityasyyy/curriculum-vitae` repository. It is never committed here.

To rotate it:

1. Create a replacement fine-grained PAT for `vityasyyy/portfolio` with the same
   two permissions.
2. Replace the `CV_DISPATCH_TOKEN` secret in `vityasyyy/curriculum-vitae`.
3. Push a CV change, confirm the resulting deploy run is dispatched, then revoke
   the old token.

## CI

`.github/workflows/ci.yml` runs on pull requests and manual dispatch. It builds,
downloads the CV, validates, and runs Lighthouse. It never deploys. CI sets
`LIGHTHOUSE_CONFIG=lighthouserc.ci.json`, which uses native throttling because
GitHub's shared runners add unattributable main-thread stalls; local
`make lighthouse` keeps the strict mobile profile in `lighthouserc.json`. CI
collects three runs and asserts the median.

## Updating content

Edit `index.html` for copy and links, and `styles.css` for layout. Keep the
facts in the brief; do not add invented metrics. The footer date is the last
commit date, injected by `make build`.

The CV is always the current file from the curriculum-vitae repo. To preview it
locally, run `make cv` after `make build`.

## Assets

Regenerate the social card after changing `tools/og.html`:

```sh
python3 -m http.server 8000 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=2000 \
  --force-device-scale-factor=1 --screenshot=assets/og-2026.png \
  --window-size=1200,630 \
  http://127.0.0.1:8000/tools/og.html
```

Regenerate the 32px favicon from the committed render wrapper, then verify it is
a 32×32 PNG:

```sh
python3 -m http.server 8000 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=2000 \
  --force-device-scale-factor=1 --screenshot=/tmp/favicon-256.png \
  --window-size=256,256 \
  http://127.0.0.1:8000/tools/favicon.html
sips -z 32 32 /tmp/favicon-256.png --out assets/favicon-32-2026.png
sips -g pixelWidth -g pixelHeight assets/favicon-32-2026.png
```

## Security

The CSP is `default-src 'none'` with same-origin styles, fonts, images, and
fetches (`connect-src 'self'`). The fetch directive is intentional: Lighthouse's
robots.txt audit is subject to the page CSP, and without it the live SEO audit
fails even though `/robots.txt` is valid. There are no scripts, inline styles,
forms, frames, or external asset requests. The site sends apex-only HSTS
(`max-age=31536000`, no subdomains or preload), `X-Content-Type-Options: nosniff`,
`X-Frame-Options: DENY`, a referrer policy, and a restrictive permissions policy.

### Cloudflare edge settings

These zone settings are part of the contract and must stay off:

- **Email Address Obfuscation**: rewrites `mailto:` links and injects an
  email-decode script that the CSP blocks.
- **Web Analytics auto-install**: injects the Cloudflare Insights beacon, which
  the CSP blocks and Lighthouse reports as a console error.
- **Managed robots.txt / Bot Preference Sync**: prepends Cloudflare's managed
  block and makes Lighthouse's robots.txt audit fail.

The site is a Pages direct upload; the Pages project has no Web Analytics tag.
