# AGENTS.md

Source for https://vityasy.me. Read `README.md` first.

## Commands

```sh
make build        # source -> dist/, injects LAST_UPDATED
make cv           # download the CV to dist/cv.pdf (never committed)
make dev          # build + http://localhost:8000
make validate     # html-validate on source + link/fragment/policy check on dist
make lighthouse   # Lighthouse CI budgets from lighthouserc.json
```

Validation order locally: `make build && make cv && make validate`.

## Conventions

- Single page, hand-written HTML and CSS. The site output must contain no
  `<script>`, no inline event handlers, no inline styles, no frameworks, no
  bundler, and no runtime dependencies.
- No external runtime requests: no CDN, web fonts, analytics, cookies, or
  embeds. System fonts only; assets are self-hosted.
- Do not invent content or metrics. Xendit is title-only. No phone. Keep the
  copy in `index.html` factual.
- Visual direction is ultra-minimal white-only HTML (Linux changelog / RFC
  style): single `720px` column on pure `#ffffff`, `#000000` ink, thin `1px`
  dividers, tight vertical spacing, raw `#0000ee` / `#551a8b` links, and
  `color-scheme: only light` to prevent browser auto-dark inversion. Zero boxes,
  shadows, or decorative chrome.
- Palette (white only): page `#ffffff`; ink `#000000`; muted `#444444`; row
  hairline `#d4d4d4`; link `#0000ee`; visited `#551a8b`. Keep ≥ 4.5:1 contrast.
- Two classic system font roles only, zero web fonts: classic serif (`Georgia`,
  `"Times New Roman"`, `Times`, `serif`) for headings and body prose; system
  monospace (`ui-monospace`, `SFMono-Regular`, `Menlo`, `Monaco`, `Consolas`,
  `"Liberation Mono"`, `monospace`) for nav, dates, status, tech stack, and
  labels.
- Section order is About, Education, Experience, Projects, Toolbox, Contact.
  Inline `<nav>` sits under the hero above `<main>` and wraps cleanly at every
  width; there is no side rail or sticky nav. Contact carries Spotify and
  Letterboxd. Keep the DOM order `header → nav → main`.
- Only real links are interactive; never add `tabindex` to non-interactive
  elements, except `tabindex="-1"` on the `<main>` skip target (a focus target,
  not a tab stop).
- The CSP in `_headers` is strict. Any inline style or script breaks it, and
  `make validate` fails on both.
- `LAST_UPDATED` is a build placeholder. Keep it in `index.html`, `404.html`,
  and `sitemap.xml`; the build replaces it with the last commit date.
- `assets/og-2026.png` is generated from `tools/og.html`; the favicon PNG is
  generated from `tools/favicon.html` over `assets/favicon-2026.svg`. `tools/`
  is not deployed.

## Gotchas

- The link check validates `dist/`; `html-validate` runs on the source. Build
  first.
- `dist/cv.pdf` is required for the `/cv.pdf` link check. Run `make cv` after a
  build, or let CI download it.
- Lighthouse is strict: all four categories 1.0, LCP ≤ 1500 ms, CLS ≤ 0.01,
  TBT ≤ 50 ms, total bytes ≤ 100 KB. Do not loosen the budgets to fix a page.
  CI collects three runs and asserts the median to absorb shared-runner TBT
  spikes; local `make lighthouse` remains one strict mobile run.
- `_headers` is only honored by Cloudflare Pages. Local servers will not send
  the CSP. HSTS stays apex-only; do not add `includeSubDomains` or `preload`
  because the zone has a wildcard tunnel record.
- `ci.yml` validates pull requests and manual runs; only `deploy.yml` deploys,
  and only from `main`. CI and deploy set `LIGHTHOUSE_CONFIG=lighthouserc.ci.json`
  for native throttling; local `make lighthouse` uses the strict mobile config.
- Cloudflare edge settings are part of the contract: keep Email Address
  Obfuscation, Web Analytics auto-install, and managed robots.txt/Bot Preference
  Sync off. They inject scripts or rewrite `mailto:` and break the CSP/Lighthouse.
  `connect-src 'self'` is intentional for the robots audit; see README § Security.
- Keep `cv.pdf` and `dist/` out of git.

## Docs

- Cloudflare Pages headers: https://developers.cloudflare.com/pages/configuration/headers/
- Lighthouse CI: https://github.com/GoogleChrome/lighthouse-ci
- html-validate: https://html-validate.org/
