#!/usr/bin/env python3
"""Check local files, fragments, and asset policy in built HTML."""

from __future__ import annotations

import argparse
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

REF_ATTRS = {
    "a": ("href",),
    "link": ("href",),
    "script": ("src",),
    "img": ("src", "srcset"),
    "source": ("src", "srcset"),
    "video": ("src", "poster"),
    "audio": ("src",),
    "iframe": ("src",),
    "object": ("data",),
    "embed": ("src",),
    "track": ("src",),
    "form": ("action",),
}

ALLOWED_SCHEMES = {"mailto", "tel"}
HTML_SUFFIXES = {".html", ".htm"}


class Document(HTMLParser):
    def __init__(self, path: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids: dict[str, int] = {}
        self.names: set[str] = set()
        self.refs: list[tuple[str, str, str, int]] = []
        self.problems: list[str] = []
        self.external: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._tag(tag, attrs, self.getpos()[0])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._tag(tag, attrs, self.getpos()[0])

    def handle_data(self, data: str) -> None:
        if "{{" in data:
            self.problems.append(f"{self.path}:{self.getpos()[0]}: unreplaced placeholder")

    def _tag(self, tag: str, attrs: list[tuple[str, str | None]], line: int) -> None:
        values = {name: (value or "") for name, value in attrs}
        where = f"{self.path}:{line}"

        if tag in {"script", "style"}:
            self.problems.append(f"{where}: <{tag}> is not allowed in the site output")
        if "style" in values:
            self.problems.append(f"{where}: inline style attribute is not allowed")
        for name, value in values.items():
            if name.startswith("on") and len(name) > 2:
                self.problems.append(f"{where}: inline event handler {name} is not allowed")
            if "{{" in value:
                self.problems.append(f"{where}: unreplaced placeholder in {name}")

        if "id" in values:
            doc_id = values["id"]
            self.ids[doc_id] = self.ids.get(doc_id, 0) + 1
        if tag == "a" and "name" in values:
            self.names.add(values["name"])

        rel = values.get("rel", "").lower().split()
        for attr in REF_ATTRS.get(tag, ()):
            if attr not in values:
                continue
            candidates = [values[attr]]
            if attr == "srcset":
                candidates = [part.strip().split(" ")[0] for part in values[attr].split(",")]
            for value in candidates:
                if not value:
                    self.problems.append(f"{where}: empty {attr}")
                    continue
                parsed = urlsplit(value)
                scheme = parsed.scheme.lower()
                if scheme in {"http", "https"} or (not scheme and parsed.netloc):
                    if tag == "a" or (tag == "link" and "canonical" in rel):
                        self.external.append(value)
                    else:
                        self.problems.append(f"{where}: external asset reference {value}")
                    continue
                if scheme in ALLOWED_SCHEMES:
                    if tag != "a":
                        self.problems.append(f"{where}: {scheme}: link on <{tag}>")
                    continue
                if scheme:
                    self.problems.append(f"{where}: unsupported URL scheme in {value}")
                    continue
                self.refs.append((tag, attr, value, line))


def load(path: Path, cache: dict[Path, Document]) -> Document:
    key = path.resolve()
    if key not in cache:
        doc = Document(key)
        doc.feed(key.read_text(encoding="utf-8"))
        doc.close()
        cache[key] = doc
    return cache[key]


def resolve(doc_path: Path, root: Path, raw: str) -> Path:
    parsed = urlsplit(raw)
    path_text = unquote(parsed.path)
    if not path_text:
        target = doc_path
    elif path_text.startswith("/"):
        target = root / path_text.lstrip("/")
    else:
        target = doc_path.parent / path_text
    if path_text.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="site root used for /absolute paths")
    parser.add_argument("files", nargs="+", type=Path, help="HTML files to check")
    args = parser.parse_args()

    root = args.root.resolve()
    cache: dict[Path, Document] = {}
    problems: list[str] = []
    local_refs = 0
    fragments = 0
    external_refs = 0

    for file in args.files:
        if not file.is_file():
            problems.append(f"{file}: file not found")
            continue
        doc = load(file, cache)

    for doc in list(cache.values()):
        for doc_id, count in doc.ids.items():
            if count > 1:
                problems.append(f"{doc.path}: duplicate id {doc_id!r}")
        for tag, attr, value, line in doc.refs:
            where = f"{doc.path}:{line}"
            parsed = urlsplit(value)
            target = resolve(doc.path, root, value)
            if not target.is_file():
                problems.append(f"{where}: missing local {attr} target {value} -> {target}")
                continue
            local_refs += 1
            fragment = unquote(parsed.fragment)
            if fragment:
                fragments += 1
                if target.suffix.lower() not in HTML_SUFFIXES:
                    problems.append(f"{where}: fragment target is not HTML: {value}")
                    continue
                target_doc = load(target, cache)
                if fragment not in target_doc.ids and fragment not in target_doc.names:
                    problems.append(f"{where}: missing fragment #{fragment} in {target}")

    for doc in cache.values():
        problems.extend(doc.problems)
        external_refs += len(doc.external)

    if problems:
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        print(f"{len(problems)} problem(s) found", file=sys.stderr)
        return 1

    print(
        f"OK: {len(cache)} HTML files, {local_refs} local references, "
        f"{fragments} fragment checks, {external_refs} external links; no scripts, "
        "inline styles, external assets, or unreplaced placeholders"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
