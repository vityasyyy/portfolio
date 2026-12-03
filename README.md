# portfolio

Source for https://vityasy.me — a single hand-written page with zero JavaScript,
zero trackers, and zero third-party runtime requests. Built to `dist/` and
deployed to Cloudflare Pages with Wrangler.

## Local commands

| Command | What it does |
|---|---|
| `make build` | Builds `dist/`; injects `LAST_UPDATED` from the last commit date; copies a root `cv.pdf` when present. |
| `make cv` | Downloads the current CV from the curriculum-vitae repo to `dist/cv.pdf`. The PDF is never committed. |
| `make dev` | Builds, then serves `dist/` at http://localhost:8000. |
| `make validate` | Runs `html-validate` on the source pages, then checks `dist/` local links, fragments, HTML asset references, scripts, inline styles, and placeholders. Requires a build and `dist/cv.pdf`. |
| `make lighthouse` | Runs Lighthouse CI against `dist/` with the budgets in `lighthouserc.json`. |

`make validate` expects `make build` and `make cv` first. In CI the CV is
downloaded after the build and before validation.

## Layout

- `index.html`, `404.html`, `styles.css` — the site.
- `assets/fonts/` — self-hosted Silkscreen 400/700 and its OFL license.
- `assets/favicon.svg`, `assets/favicon-32.png`, `assets/og.png` — icons and social card.
- `tools/og.html` — source for the 1200×630 OG card. Not deployed.
- `tools/check-links.py` — dependency-free link and policy checker used by `make validate`.
- `_headers` — CSP and cache headers, applied by Cloudflare Pages.
- `dist/` — build output. Gitignored.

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
`make lighthouse` keeps the strict mobile config.

Secrets required in this repository: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
The CV repo can send the `cv-updated` dispatch with its own cross-repo token
(`CV_DISPATCH_TOKEN`), added later in that repo. This workflow needs no PAT.

## CI

`.github/workflows/ci.yml` runs on pull requests and manual dispatch. It builds,
downloads the CV, validates, and runs Lighthouse. It never deploys. CI sets
`LIGHTHOUSE_CONFIG=lighthouserc.ci.json`, which uses native throttling because
GitHub's shared runners add unattributable main-thread stalls; local
`make lighthouse` keeps the strict mobile profile in `lighthouserc.json`.

## Updating content

Edit `index.html` for copy and links, and `styles.css` for layout. Keep the
facts in the brief; do not add invented metrics. The footer date is the last
commit date, injected by `make build`.

The CV is always the current file from the curriculum-vitae repo. To preview it
locally, run `make cv` after `make build`.

## Assets

Fonts are Silkscreen from Fontsource, licensed under the SIL Open Font License
1.1 (`assets/fonts/OFL.txt`). Preload only the 400 weight.

Regenerate the social card after changing its source:

```sh
python3 -m http.server 8000 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --hide-scrollbars --virtual-time-budget=2000 \
  --screenshot=assets/og.png --window-size=1200,630 \
  http://127.0.0.1:8000/tools/og.html
```

Regenerate the 32px favicon from `assets/favicon.svg` with the same Chrome
screenshot command at `--window-size=32,32`, then verify it is a 32×32 PNG.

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
