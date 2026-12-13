# portfolio

Source for https://vityasy.me: a single hand-written page with zero JavaScript,
zero trackers, and zero third-party runtime requests. The visual direction is a
lean GeoCities/Yahoo!-directory homepage: cream confetti paper, silver bevels,
colored section bars, and a full-width section directory bar. Built to `dist/`
and deployed to Cloudflare Pages with Wrangler.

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
- `assets/fonts/`: self-hosted Comic Neue 400/700 and Departure Mono 1.500, with both OFL licenses.
- `assets/favicon-2026.svg`, `assets/favicon-32-2026.png`, `assets/og-2026.png`: icons and social card.
- `tools/og.html`: source for the 1200×630 OG card. Not deployed.
- `tools/favicon.html`: 256px render source for the 32px favicon. Not deployed.
- `tools/check-links.py`: dependency-free link and policy checker used by `make validate`.
- `_headers`: CSP and cache headers, applied by Cloudflare Pages.
- `dist/`: build output. Gitignored.

## Design

### Type

Three families, in order of use:

- **Display** — Comic Sans MS / Comic Sans when installed, otherwise
  self-hosted Comic Neue 400/700 declared with `local()` before the woff2. Used
  for the name, section titles, project titles, role names, and the education
  school/degree.
- **Body** — Verdana, Geneva, Tahoma, sans-serif. Used for paragraphs, project
  and experience descriptions, coursework, and links.
- **Meta** — Departure Mono 1.500 (OFL, self-hosted, 22.5 KB). Used for nav
  labels, SECTIONS, dates, tags, the status strip, `CURRENT`,
  `in progress`, GPA, metadata, and the footer timestamp. Its license is
  `assets/fonts/OFL-departure-mono.txt`.

The index preloads all three fonts. The 404 uses the same hierarchy without the
Departure Mono preload. Courier New remains only as the mono fallback.

### Palette

| Token | Value | Use |
|---|---|---|
| Cream | `#fff4d6` | Page, confetti tile |
| Paper | `#ffffff` | Panels, cards |
| Sand | `#f6e7c8` | Project cards |
| Silver | `#d9d9d9` | Bevels, buttons |
| Ink | `#1a1a1a` | Body text, borders |
| Muted | `#5a4a3a` | Metadata |
| Link | `#0000ee` | Links |
| Visited | `#6a1b9a` | Visited links |
| Hover | `#c2185b` | White-on-magenta hover |
| Purple | `#5b2a86` | Header, Projects title bar |
| Blue | `#1f4ea8` | Education title bar |
| Teal | `#007c7c` | Experience title bar |
| Orange | `#ff7a00` | About title bar |
| Magenta | `#ff2e88` | Accents, name shadow, pattern |
| Deep magenta | `#d6006e` | Contact title bar |
| Yellow | `#ffd23f` | Name, status strip, Toolbox title bar |
| Lime | `#8bd450` | Confetti, rainbow rule |

Body copy is 16–17px; section titles are 28px; metadata is 12–13px Departure
Mono. Hover uses `#c2185b` rather than the brighter accent magenta so white text
keeps 4.5:1 contrast.

### Layout

The page follows the CV order: About → Education → Experience → Projects →
Toolbox → Contact. A full-width SECTIONS directory bar sits under the hero at
every width, above `<main>`: six columns above 860px, three at 860px and below,
and two at 400px and below. Content spans the full wrap; there is no side rail,
and the bar is not sticky. Contact also carries the Spotify and Letterboxd
links. The project grid is two columns until 700px, then one. The header
carries a CSS confetti pattern and a thick rainbow rule. Tags are plain labels;
only real links and the three hero CTAs are interactive.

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

Fonts are Comic Neue 400/700 from Fontsource, licensed under the SIL Open Font
License 1.1 (`assets/fonts/OFL.txt`), and Departure Mono 1.500 by Helena Zhang
(`assets/fonts/OFL-departure-mono.txt`). The index preloads all three fonts; the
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
