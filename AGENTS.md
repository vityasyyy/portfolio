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
  embeds. Assets are self-hosted.
- Do not invent content or metrics. Xendit is title-only. No phone. Keep the
  copy in `index.html` factual.
- Visual direction is GeoCities/Yahoo!-directory: cream confetti page, white
  and sand panels, chunky silver/white/gray bevels, colored section bars, hard
  offset shadows. No modern rounded cards or soft shadows.
- Palette: page `#fff4d6`; panels `#ffffff`, `#f6e7c8`, `#d9d9d9`; ink
  `#1a1a1a`; muted `#5a4a3a`; links `#0000ee`, visited `#6a1b9a`, hover white
  on `#c2185b`; purple `#5b2a86`; teal `#007c7c`; orange `#ff7a00`; magenta
  `#ff2e88`; deep magenta bar `#d6006e`; yellow `#ffd23f`; lime `#8bd450`.
  Hover uses the deeper magenta so white text keeps 4.5:1 contrast.
- Comic Sans MS / Comic Sans are used when installed; the self-hosted fallback
  is Comic Neue 400/700 declared with `local()` before the woff2. Metadata and
  code use Courier New. Do not add another font, and do not reintroduce pixel
  typefaces.
- Section title bars: Work purple, Experience teal, About orange, Contact deep
  magenta. Tags are plain labels, not beveled buttons. Only real links are
  interactive; never add `tabindex` to non-interactive elements, except
  `tabindex="-1"` on the `<main>` skip target (a focus target, not a tab stop).
- Desktop has a 200px left rail with SECTIONS and ELSEWHERE. Below 860px the
  sections become a compact `Jump to` strip under the hero and the elsewhere
  links move after Contact. Keep the DOM order `jump → main → elsewhere`.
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
  Both Comic Neue weights are preloaded; recheck CLS and total bytes if you add
  assets. CI collects three runs and asserts the median to absorb shared-runner
  TBT spikes; local `make lighthouse` remains one strict mobile run.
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
