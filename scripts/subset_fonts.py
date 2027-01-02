#!/usr/bin/env python3
"""Subset the sphinx_rtd_theme webfonts: Lato and Roboto Slab to Latin, Font Awesome 4.7 to the icons the theme draws.

sphinx_rtd_theme ships full Lato/Roboto Slab woff2 files (Latin, Greek, Cyrillic, Vietnamese,
IPA: about 3,000 glyphs, 183-196 KB each for Lato). The docs are English, so every page downloads
about 0.5-0.7 MB of fonts for glyphs it never shows. Files in html_static_path are copied after the
theme's static files, so writing subsets to src/_static/css/fonts/<same name>.woff2 replaces the
theme's copies in the build without changing theme.css or conf.py.

theme.css also embeds Font Awesome 4.7 (77 KB woff2, 675 icons), but a built page draws at most
about ten of them (home, bars, GitHub, prev/next arrows, admonition, download, nav expand/collapse, plus the
caret/book of the RTD version menu). FA_UNICODES lists those; --check fails if any theme.css rule
whose classes all occur in the built HTML/JS, or any page text, uses an FA codepoint not in the subset.

  # needs fontTools, which poetry install does not provide: pip install "fonttools[woff]>=4.50" (CI does the same)
  python scripts/subset_fonts.py            # regenerate src/_static/css/fonts/*.woff2 from the installed theme
  python scripts/subset_fonts.py --check _build/html
      # fail if a character in the built pages is covered by the original font but not by the subset
      # (it would render in the fallback font), or if the committed subsets are stale for the installed theme.
"""
import argparse, glob, hashlib, html, io, json, os, re, sys
from pathlib import Path
from html.parser import HTMLParser

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/_static/css/fonts"
FONTS = ["lato-normal", "lato-bold", "lato-normal-italic", "lato-bold-italic", "Roboto-Slab-Regular", "Roboto-Slab-Bold"]
# Google Fonts' "latin" range plus Latin Extended-A (European names such as č, ł, ő) and the Arrows block
# (the docs use U+2192), and U+25CF (appeared in a _modules source listing; code is monospace and unscanned, so kept only as slack). Full latin-ext would add ~1,000 Lato glyphs (+50 KB per face) for Vietnamese/IPA.
UNICODES = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
            "U+2000-206F,U+20AC,U+2122,U+2190-21FF,U+2212,U+2215,U+FEFF,U+FFFD,U+0100-017F,U+25CF")
# Font Awesome 4.7: icons reachable from the built pages (see fa_reachable()), plus the 10 non-PUA
# codepoints FA maps (space, (c), (R), TM, ...) so FA-family text measures exactly as with the full font.
FA = "fontawesome-webfont"
FA_ICONS = {
    0xF015: "home (sidebar project link, breadcrumbs)", 0xF02D: "book (RTD version menu, js/versions.js)",
    0xF019: "download (:download: links)",
    0xF06A: "exclamation-circle (admonition titles)", 0xF09B: "github (Edit on GitHub)",
    0xF0A8: "arrow-circle-left (Previous)", 0xF0A9: "arrow-circle-right (Next)", 0xF0C9: "bars (mobile nav)",
    0xF0D7: "caret-down (RTD version menu / version switch)", 0xF147: "minus-square-o (nav collapse)",
    0xF196: "plus-square-o (nav expand)",
}
FA_UNICODES = "U+0020,U+00A8-00A9,U+00AE,U+00B4,U+00C6,U+00D8,U+2122,U+221E,U+2260," + ",".join(f"U+{c:04X}" for c in sorted(FA_ICONS))
MANIFEST = ROOT / "scripts/subset_fonts.json"  # kept out of _static so it isn't published


def theme_fonts() -> Path:
    import sphinx_rtd_theme
    return Path(sphinx_rtd_theme.__file__).parent / "static/css/fonts"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def build() -> None:
    import sphinx_rtd_theme
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"sphinx_rtd_theme": sphinx_rtd_theme.__version__, "unicodes": UNICODES, "fa_unicodes": FA_UNICODES, "fonts": {}}
    for name in FONTS + [FA]:
        raw = (theme_fonts() / f"{name}.woff2").read_bytes()
        font = TTFont(io.BytesIO(raw))
        opts = subset.Options()
        opts.flavor = "woff2"
        # fontTools' default feature list keeps kern/liga/calt/ccmp/mark etc.; the theme sets no font-feature-settings.
        opts.name_IDs = ["*"]          # keep the OFL licence/copyright records
        opts.name_languages = ["*"]
        opts.hinting = True            # keep TrueType hinting so rendering matches the full font
        opts.notdef_outline = True
        opts.drop_tables += ["FFTM"]   # FontForge timestamp in Font Awesome; fontTools would drop it anyway, with a warning
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=subset.parse_unicodes(FA_UNICODES if name == FA else UNICODES))
        sub.subset(font)
        font.recalcTimestamp = False   # deterministic output
        if name == FA:
            # Keep the full font's head bounding box: with the recalculated (smaller) box Chrome antialiases
            # the home icon differently (46-90 px, max delta 6/255 in the report's screenshot diff); with it, 0 px.
            font.recalcBBoxes = False
            src_head = TTFont(io.BytesIO(raw))["head"]
            for k in ("xMin", "yMin", "xMax", "yMax"):
                setattr(font["head"], k, getattr(src_head, k))
        buf = io.BytesIO(); font.save(buf); out = buf.getvalue()
        (OUT / f"{name}.woff2").write_bytes(out)
        manifest["fonts"][name] = {"source_sha256": sha(raw), "source_bytes": len(raw), "subset_sha256": sha(out), "subset_bytes": len(out)}
        print(f"{name}.woff2: {len(raw):,} -> {len(out):,} B")
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")


def page_chars(html_dir: Path) -> dict[str, str]:
    seen: dict[str, str] = {}
    for p in sorted(html_dir.rglob("*.html")):
        s = p.read_text(encoding="utf-8", errors="replace")
        # script/style are not text; pre/code render in the theme's monospace stack, not Lato/Roboto Slab
        s = re.sub(r"<(script|style|pre|code)\b.*?</\1>", " ", s, flags=re.S | re.I)
        for ch in html.unescape(re.sub(r"<[^>]+>", " ", s)):
            seen.setdefault(ch, str(p.relative_to(html_dir)))
    return seen


def fa_reachable(html_dir: Path) -> dict[int, str]:
    """Private-use (icon) codepoints a built page can draw: every content: value in the built CSS whose
    selector's class names all occur in the built HTML or in the JS that adds markup (theme.js, versions.js),
    plus private-use characters in page text. A superset of what headless Chrome renders (the report's scan)."""
    classes: set[str] = set()

    class ClassParser(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for name, value in attrs:
                if name == "class" and value:
                    classes.update(value.split())

    for p in html_dir.rglob("*.html"):
        parser = ClassParser()
        parser.feed(p.read_text(encoding="utf-8", errors="replace"))
        parser.close()
    for p in (html_dir / "_static").rglob("*.js"):
        for attr in re.findall(r'class=\\?["\']([^"\'\\]*)', p.read_text(encoding="utf-8", errors="replace")):
            classes |= set(attr.split())
    used: dict[int, str] = {}
    for p in sorted((html_dir / "_static").rglob("*.css")):
        css = re.sub(r"/\*.*?\*/", "", p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            for val in re.findall(r'content:\s*"([^"]*)"', body):
                cps = [int(h, 16) for h in re.findall(r"\\([0-9a-fA-F]{4,6}) ?", val)]
                cps += [ord(c) for c in re.sub(r"\\[0-9a-fA-F]{4,6} ?", "", val)]
                for s in sel.split(","):
                    names = re.findall(r"\.([A-Za-z0-9_-]+)", s)
                    if names and all(n in classes for n in names):
                        for cp in cps:
                            if 0xE000 <= cp <= 0xF8FF:
                                used.setdefault(cp, f"{p.name}: {s.strip()}")
    for ch, page in page_chars(html_dir).items():
        if 0xE000 <= ord(ch) <= 0xF8FF:
            used.setdefault(ord(ch), page)
    return used


def check(html_dir: Path) -> int:
    import sphinx_rtd_theme
    errors = []
    manifest = json.loads(MANIFEST.read_text())
    if manifest["sphinx_rtd_theme"] != sphinx_rtd_theme.__version__:
        errors.append(f"subsets were made from sphinx_rtd_theme {manifest['sphinx_rtd_theme']}, installed is {sphinx_rtd_theme.__version__}: re-run scripts/subset_fonts.py")
    if manifest["unicodes"] != UNICODES or manifest.get("fa_unicodes") != FA_UNICODES:
        errors.append("UNICODES differs from the range the committed subsets were built with: re-run scripts/subset_fonts.py")
    chars = page_chars(html_dir)
    for name in FONTS + [FA]:
        raw = (theme_fonts() / f"{name}.woff2").read_bytes()
        if sha(raw) != manifest["fonts"][name]["source_sha256"]:
            errors.append(f"{name}.woff2 in the installed theme changed: re-run scripts/subset_fonts.py")
        built = html_dir / "_static/css/fonts" / f"{name}.woff2"
        if sha(built.read_bytes()) != manifest["fonts"][name]["subset_sha256"]:
            errors.append(f"{built} is not the committed subset (html_static_path override not applied?)")
        full = set(TTFont(io.BytesIO(raw)).getBestCmap())
        have = set(TTFont(built).getBestCmap())
        for ch, page in chars.items():
            if ord(ch) in full and ord(ch) not in have:
                errors.append(f"{name}: U+{ord(ch):04X} {ch!r} (first in {page}) is in the full font but not the subset: extend {'FA_ICONS' if name == FA else 'UNICODES'}")
    fa_full = set(TTFont(theme_fonts() / f"{FA}.woff2").getBestCmap())
    fa_have = set(TTFont(html_dir / "_static/css/fonts" / f"{FA}.woff2").getBestCmap())
    reachable = fa_reachable(html_dir)
    for cp, where in sorted(reachable.items()):
        if cp in fa_full and cp not in fa_have:
            errors.append(f"{FA}: U+{cp:04X} is drawn by {where} but is not in the subset: add it to FA_ICONS")
    for e in errors:
        print("ERROR:", e)
    if not errors:
        print(f"ok: {len(FONTS) + 1} subset fonts in the build; {len(chars)} distinct characters across the pages all covered where the full fonts cover them; "
              f"{len(reachable)} reachable Font Awesome icons ({', '.join(f'U+{c:04X}' for c in sorted(reachable))}) all in the subset")
    return 1 if errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", metavar="HTML_DIR", type=Path)
    a = ap.parse_args()
    sys.exit(check(a.check) if a.check else build())
