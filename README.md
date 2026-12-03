# portfolio

Source for https://vityasy.me: a single hand-written page with zero JavaScript,
zero trackers, and zero third-party runtime requests. The visual direction is a
lean GeoCities/Yahoo!-directory homepage: cream confetti paper, silver bevels,
colored section bars, and a left link rail. Built to `dist/` and deployed to
Cloudflare Pages with Wrangler.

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

- `index.html`, `404.html`, `styles.css`: the site.
- `assets/fonts/`: self-hosted Comic Neue 400/700 and its OFL license.
- `assets/favicon-2026.svg`, `assets/favicon-32-2026.png`, `assets/og-2026.png`: icons and social card.
- `tools/og.html`: source for the 1200×630 OG card. Not deployed.
- `tools/favicon.html`: 256px render source for the 32px favicon. Not deployed.
- `tools/check-links.py`: dependency-free link and policy checker used by `make validate`.
- `_headers`: CSP and cache headers, applied by Cloudflare Pages.
- `dist/`: build output. Gitignored.

## Design

### Type

Comic Sans MS / Comic Sans is used when installed. Everywhere else the page
falls back to self-hosted Comic Neue 400/700, declared with `local()` before the
woff2 so macOS and Windows use the installed font. Both weights are preloaded.
Small metadata and code use Courier New. There is no other font and no pixel
typeface.

### Palette

| Token | Value | Use |
|---|---|---|
| Cream | `#fff4d6` | Page, confetti tile |
| Paper | `#ffffff` | Panels, cards |
| Sand | `#f6e7c8` | Work cards |
| Silver | `#d9d9d9` | Bevels, buttons |
| Ink | `#1a1a1a` | Body text, borders |
| Muted | `#5a4a3a` | Metadata |
| Link | `#0000ee` | Links |
| Visited | `#6a1b9a` | Visited links |
| Hover | `#c2185b` | White-on-magenta hover |
| Purple | `#5b2a86` | Header, Work title bar |
| Teal | `#007c7c` | Experience title bar |
| Orange | `#ff7a00` | About title bar |
| Magenta | `#ff2e88` | Accents, name shadow, pattern |
| Deep magenta | `#d6006e` | Contact title bar |
| Yellow | `#ffd23f` | Name, status strip, labels |
| Lime | `#8bd450` | Confetti, rainbow rule |

Body copy is 17–18px; section titles are 28px; metadata is 12–13px Courier.
Hover uses `#c2185b` rather than the brighter accent magenta so white text keeps
4.5:1 contrast.

### Layout

Desktop gets a 200px left rail with SECTIONS and ELSEWHERE. Below 860px the
sections become a compact `Jump to` strip under the hero, and the elsewhere
links move below Contact. The work grid is two columns until 700px, then one.
The header carries a CSS confetti pattern and a thick rainbow rule. Tags are
plain labels; only real links and the three hero CTAs are interactive.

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
The CV repo can send the `cv-updated` dispatch with its own cross-repo token
(`CV_DISPATCH_TOKEN`), added later in that repo. This workflow needs no PAT.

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

Fonts are Comic Neue from Fontsource, licensed under the SIL Open Font License
1.1 (`assets/fonts/OFL.txt`). Both the 400 and 700 weights are preloaded; the
site total stays under the Lighthouse 100 KB budget. Regenerate the social card
after changing its source:

```sh
python3 -m http.server 8000 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=5000 \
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
