"""Deterministic static site & visual lesson lint gate for GitHub Pages (`docs/`).

Checks (pure stdlib, runs identically offline in VM and in GitHub Actions):
  1. Every HTML page in `docs/` has exactly one canonical `<header data-ncp-nav="v1">`
     containing the identical link keys, labels, order, relative targets, and a single
     `aria-current="page"` matching its section.
  2. Every internal relative link (`a[href]`, `link[href]`, `script[src]`, `img[src]`)
     resolves to an existing file within `docs/` (zero dead links).
  3. Every visual lesson (`docs/lessons/*.html`, excluding `index.html`):
     - Is byte-identical to its single source of truth in `lessons/`.
     - Contains 0 `<canvas>` elements (and no `createElement('canvas')`).
     - Contains at most 3 `.story-card` sections (strictly focused).
     - Contains no risky Unicode glyph symbols inside SVG `<text>` (avoids `▯` tofu boxes).
     - Embeds `<meta name="ncp-cmd-id" ...>` and `<!-- ncp-deploy-marker: ... -->`.

Run:
    python3 scripts/lint_pages.py
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
LESSONS_DIR = REPO_ROOT / "lessons"

CANONICAL_NAV: list[tuple[str, str, str]] = [
    ("home", "首页", "index.html"),
    ("tutorials", "教程", "tutorials/ch01-03-neural-networks-backprop.html"),
    ("slides", "PPT", "slides/ch01-03.html"),
    ("flashcards", "闪卡", "flashcards/ch01-03.html"),
    ("lessons", "图解", "lessons/index.html"),
    ("glossary", "术语表", "glossary.html"),
]
MAX_LESSON_CARDS = 3
RISKY_SVG_GLYPHS = set("✓✔✗✘❌▯□☑☒")


def expected_active_key(rel_path: Path) -> str:
    parts = rel_path.parts
    if parts == ("index.html",):
        return "home"
    if parts == ("glossary.html",):
        return "glossary"
    if parts[0] in ("tutorials", "slides", "flashcards", "lessons"):
        return parts[0]
    return "home"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headers_with_nav = 0
        self._in_canonical_header = False
        self._header_depth = 0
        self._in_nav_link = False
        self._cur_nav_attrs: dict[str, str] = {}
        self._cur_nav_text: list[str] = []
        self.nav_links: list[dict[str, str]] = []
        self.canvas_count = 0
        self.story_card_count = 0
        self.cmd_meta_count = 0
        self.rel_refs: list[tuple[str, str]] = []
        self._in_svg = 0
        self._in_svg_text = 0
        self.svg_text_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        amap = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()

        if t == "header":
            if self._in_canonical_header:
                self._header_depth += 1
            elif amap.get("data-ncp-nav") == "v1":
                self.headers_with_nav += 1
                self._in_canonical_header = True
                self._header_depth = 1

        if self._in_canonical_header and t == "a" and "data-nav" in amap:
            self._in_nav_link = True
            self._cur_nav_attrs = amap
            self._cur_nav_text = []

        if t == "canvas":
            self.canvas_count += 1

        if t == "section" or t == "article" or t == "div":
            classes = amap.get("class", "").split()
            if "story-card" in classes or "data-lesson-card" in amap:
                self.story_card_count += 1

        if t == "meta" and amap.get("name", "").lower() == "ncp-cmd-id" and amap.get("content", "").strip():
            self.cmd_meta_count += 1

        if t == "svg":
            self._in_svg += 1
        elif self._in_svg > 0 and t == "text":
            self._in_svg_text += 1

        if t in ("a", "link") and amap.get("href"):
            self.rel_refs.append((f"{t}[href]", amap["href"]))
        elif t in ("script", "img") and amap.get("src"):
            self.rel_refs.append((f"{t}[src]", amap["src"]))

    def handle_data(self, data: str) -> None:
        if self._in_nav_link:
            self._cur_nav_text.append(data)
        if self._in_svg > 0 and self._in_svg_text > 0:
            self.svg_text_chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "a" and self._in_nav_link:
            self.nav_links.append(
                {
                    "key": self._cur_nav_attrs.get("data-nav", ""),
                    "label": "".join(self._cur_nav_text).strip(),
                    "href": self._cur_nav_attrs.get("href", ""),
                    "aria_current": self._cur_nav_attrs.get("aria-current", ""),
                }
            )
            self._in_nav_link = False
        if t == "header" and self._in_canonical_header:
            self._header_depth -= 1
            if self._header_depth == 0:
                self._in_canonical_header = False
        if t == "text" and self._in_svg_text > 0:
            self._in_svg_text -= 1
        if t == "svg" and self._in_svg > 0:
            self._in_svg -= 1


def is_external_or_fragment(ref: str) -> bool:
    s = ref.strip()
    if not s or s.startswith("#") or s.startswith("//"):
        return True
    parsed = urlparse(s)
    return parsed.scheme in ("http", "https", "mailto", "tel", "data", "javascript")


def lint_all() -> list[str]:
    errors: list[str] = []
    if not DOCS_DIR.exists():
        return [f"Missing docs directory: {DOCS_DIR}"]

    html_files = sorted(DOCS_DIR.rglob("*.html"))
    if not html_files:
        return ["No HTML files found under docs/"]

    expected_keys_labels = [(k, lbl) for k, lbl, _ in CANONICAL_NAV]
    expected_targets = {k: (DOCS_DIR / target).resolve() for k, _, target in CANONICAL_NAV}

    for page in html_files:
        rel = page.relative_to(DOCS_DIR)
        raw = page.read_text(encoding="utf-8")
        inspector = PageInspector()
        inspector.feed(raw)

        # 1. Canonical Top Nav check
        if inspector.headers_with_nav != 1:
            errors.append(f"[{rel}] Expected exactly 1 <header data-ncp-nav=\"v1\">, found {inspector.headers_with_nav}.")
        else:
            got_keys_labels = [(lnk["key"], lnk["label"]) for lnk in inspector.nav_links]
            if got_keys_labels != expected_keys_labels:
                errors.append(
                    f"[{rel}] Canonical nav mismatch: got {got_keys_labels}, expected {expected_keys_labels}."
                )
            exp_active = expected_active_key(rel)
            active_keys = [lnk["key"] for lnk in inspector.nav_links if lnk["aria_current"] == "page"]
            if active_keys != [exp_active]:
                errors.append(
                    f"[{rel}] Active nav mismatch: got aria-current='page' on {active_keys}, expected [{exp_active}]."
                )
            for lnk in inspector.nav_links:
                if lnk["key"] in expected_targets:
                    resolved = (page.parent / unquote(urlparse(lnk["href"]).path)).resolve()
                    if resolved != expected_targets[lnk["key"]]:
                        errors.append(
                            f"[{rel}] Nav link '{lnk['key']}' resolves to {resolved}, expected {expected_targets[lnk['key']]}."
                        )

        # 2. Internal relative links resolve to existing files inside docs/
        docs_root = DOCS_DIR.resolve()
        for src_attr, ref in inspector.rel_refs:
            if is_external_or_fragment(ref):
                continue
            ref_path = unquote(urlparse(ref).path)
            if not ref_path:
                continue
            resolved = (page.parent / ref_path).resolve()
            try:
                resolved.relative_to(docs_root)
            except ValueError:
                errors.append(f"[{rel}] {src_attr} escapes docs/: {ref!r}")
                continue
            if not resolved.exists():
                errors.append(f"[{rel}] Dead relative link ({src_attr}): {ref!r} -> {resolved}")

        # 3. Visual lesson strict checks
        if rel.parts[0] == "lessons" and rel.name != "index.html":
            src_lesson = LESSONS_DIR / rel.name
            if not src_lesson.exists() or src_lesson.read_bytes() != page.read_bytes():
                errors.append(f"[{rel}] Out of sync with source {src_lesson.relative_to(REPO_ROOT)}.")
            if inspector.canvas_count > 0 or re.search(r"createElement\(\s*['\"]canvas['\"]\s*\)", raw):
                errors.append(f"[{rel}] Visual lessons must use pure inline SVG (found <canvas>).")
            if inspector.story_card_count == 0 or inspector.story_card_count > MAX_LESSON_CARDS:
                errors.append(
                    f"[{rel}] Visual lessons must have 1..{MAX_LESSON_CARDS} cards, found {inspector.story_card_count}."
                )
            if inspector.cmd_meta_count == 0 or "ncp-deploy-marker:" not in raw:
                errors.append(f"[{rel}] Missing <meta name=\"ncp-cmd-id\"> or <!-- ncp-deploy-marker: ... -->.")

            # Scan SVG text blocks (both static and template-string SVG <text> in JS)
            svg_text_all = list(inspector.svg_text_chunks)
            svg_text_all.extend(re.findall(r"<text\b[^>]*>([^<]*)</text>", raw, flags=re.IGNORECASE))
            bad_chars = sorted({ch for chunk in svg_text_all for ch in chunk if ch in RISKY_SVG_GLYPHS})
            if bad_chars:
                errors.append(
                    f"[{rel}] Risky missing-glyph symbols in SVG <text>: {bad_chars} (use crisp SVG <path> instead)."
                )

    return errors


def main() -> None:
    errors = lint_all()
    page_count = len(list(DOCS_DIR.rglob("*.html"))) if DOCS_DIR.exists() else 0
    if errors:
        print(f"LINT FAILED ({len(errors)} error(s) across {page_count} HTML pages):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)
    print(f"LINT PASS ({page_count} HTML pages verified: canonical top-nav, internal links, pure SVG <= {MAX_LESSON_CARDS} cards).")


if __name__ == "__main__":
    main()
