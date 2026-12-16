#!/usr/bin/env python3
"""Subset the sphinx_rtd_theme webfonts (Lato, Roboto Slab) to Latin.

sphinx_rtd_theme ships full Lato/Roboto Slab woff2 files (Latin, Greek, Cyrillic, Vietnamese,
IPA: about 3,000 glyphs, 183-196 KB each for Lato). The docs are English, so every page downloads
about 0.5-0.7 MB of fonts for glyphs it never shows. Files in html_static_path are copied after the
theme's static files, so writing subsets to src/_static/css/fonts/<same name>.woff2 replaces the
theme's copies in the build without changing theme.css or conf.py.

  # needs fontTools, which poetry install does not provide: pip install "fonttools[woff]>=4.50" (CI does the same)
  python scripts/subset_fonts.py            # regenerate src/_static/css/fonts/*.woff2 from the installed theme
  python scripts/subset_fonts.py --check _build/html
      # fail if a character in the built pages is covered by the original font but not by the subset
      # (it would render in the fallback font), or if the committed subsets are stale for the installed theme.
"""
import argparse, glob, hashlib, html, io, json, os, re, sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/_static/css/fonts"
FONTS = ["lato-normal", "lato-bold", "lato-normal-italic", "lato-bold-italic", "Roboto-Slab-Regular", "Roboto-Slab-Bold"]
# Google Fonts' "latin" range plus Latin Extended-A (European names such as č, ł, ő) and the Arrows block
# (the docs use U+2192), and U+25CF (appeared in a _modules source listing; code is monospace and unscanned, so kept only as slack). Full latin-ext would add ~1,000 Lato glyphs (+50 KB per face) for Vietnamese/IPA.
UNICODES = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
            "U+2000-206F,U+20AC,U+2122,U+2190-21FF,U+2212,U+2215,U+FEFF,U+FFFD,U+0100-017F,U+25CF")
MANIFEST = ROOT / "scripts/subset_fonts.json"  # kept out of _static so it isn't published


def theme_fonts() -> Path:
    import sphinx_rtd_theme
    return Path(sphinx_rtd_theme.__file__).parent / "static/css/fonts"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def build() -> None:
    import sphinx_rtd_theme
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"sphinx_rtd_theme": sphinx_rtd_theme.__version__, "unicodes": UNICODES, "fonts": {}}
    for name in FONTS:
        raw = (theme_fonts() / f"{name}.woff2").read_bytes()
        font = TTFont(io.BytesIO(raw))
        opts = subset.Options()
        opts.flavor = "woff2"
        # fontTools' default feature list keeps kern/liga/calt/ccmp/mark etc.; the theme sets no font-feature-settings.
        opts.name_IDs = ["*"]          # keep the OFL licence/copyright records
        opts.name_languages = ["*"]
        opts.hinting = True            # keep TrueType hinting so rendering matches the full font
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=subset.parse_unicodes(UNICODES))
        sub.subset(font)
        font.recalcTimestamp = False   # deterministic output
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


def check(html_dir: Path) -> int:
    import sphinx_rtd_theme
    errors = []
    manifest = json.loads(MANIFEST.read_text())
    if manifest["sphinx_rtd_theme"] != sphinx_rtd_theme.__version__:
        errors.append(f"subsets were made from sphinx_rtd_theme {manifest['sphinx_rtd_theme']}, installed is {sphinx_rtd_theme.__version__}: re-run scripts/subset_fonts.py")
    if manifest["unicodes"] != UNICODES:
        errors.append("UNICODES differs from the range the committed subsets were built with: re-run scripts/subset_fonts.py")
    chars = page_chars(html_dir)
    for name in FONTS:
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
                errors.append(f"{name}: U+{ord(ch):04X} {ch!r} (first in {page}) is in the full font but not the subset: extend UNICODES")
    for e in errors:
        print("ERROR:", e)
    if not errors:
        print(f"ok: {len(FONTS)} subset fonts in the build; {len(chars)} distinct characters across the pages all covered where the full fonts cover them")
    return 1 if errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", metavar="HTML_DIR", type=Path)
    a = ap.parse_args()
    sys.exit(check(a.check) if a.check else build())
