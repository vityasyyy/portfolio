SHELL := /bin/sh

DIST := dist
CV_URL := https://raw.githubusercontent.com/vityasyyy/curriculum-vitae/main/Muhammad_Argya_Vityasy_CV.pdf
LAST_UPDATED ?= $(shell git log -1 --format=%cs 2>/dev/null || date -u +%F)
ASSET_VERSION ?= $(shell git rev-parse --short HEAD 2>/dev/null || date -u +%s)
LIGHTHOUSE_CONFIG ?= lighthouserc.json
CHROME ?= $(shell command -v google-chrome 2>/dev/null || command -v google-chrome-stable 2>/dev/null || command -v chromium 2>/dev/null || echo "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

.PHONY: all build clean cv dev validate lighthouse

all: build

build:
	rm -rf $(DIST)
	mkdir -p $(DIST)/assets
	cp index.html 404.html styles.css robots.txt sitemap.xml _headers $(DIST)/
	cp -R assets/. $(DIST)/assets/
	@for f in $(DIST)/index.html $(DIST)/404.html $(DIST)/sitemap.xml; do \
		sed -i.bak -e 's/{{LAST_UPDATED}}/$(LAST_UPDATED)/g' -e 's/{{ASSET_VERSION}}/$(ASSET_VERSION)/g' "$$f"; \
		rm -f "$$f.bak"; \
	done
	@if [ -f cv.pdf ]; then cp cv.pdf $(DIST)/cv.pdf; fi
	@if grep -q '{{' $(DIST)/index.html $(DIST)/404.html $(DIST)/sitemap.xml; then \
		echo "error: unreplaced placeholder remains in $(DIST)" >&2; \
		exit 1; \
	fi
	@echo "built $(DIST) (last updated $(LAST_UPDATED))"

cv:
	mkdir -p $(DIST)
	curl -fL --retry 3 --retry-delay 2 -o $(DIST)/cv.pdf "$(CV_URL)"
	@test -s $(DIST)/cv.pdf
	@echo "saved $(DIST)/cv.pdf ($$(wc -c < $(DIST)/cv.pdf) bytes)"

dev: build
	python3 -m http.server 8000 --directory $(DIST)

validate:
	@test -f $(DIST)/index.html || { echo "error: run make build first" >&2; exit 1; }
	npx --yes html-validate@latest index.html 404.html
	python3 tools/check-links.py --root $(DIST) $(DIST)/index.html $(DIST)/404.html

lighthouse:
	@test -f $(DIST)/index.html || { echo "error: run make build first" >&2; exit 1; }
	CHROME_PATH="$(CHROME)" npx --yes @lhci/cli@latest autorun --config=$(LIGHTHOUSE_CONFIG)

clean:
	rm -rf $(DIST) .lighthouseci
