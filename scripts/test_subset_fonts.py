"""Regression checks for the built-page Font Awesome coverage guard.

Run with: python -m unittest discover -s scripts -p 'test_*.py'
"""
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

import subset_fonts as fonts


class FontAwesomeCoverageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "_static/css").mkdir(parents=True)
        (self.root / "_static/js").mkdir()
        # Use the installed theme's actual selectors/content escapes, not a
        # reimplementation of them. These are the inputs scanned in CI.
        css = fonts.theme_fonts().parent / "theme.css"
        (self.root / "_static/css/theme.css").write_bytes(css.read_bytes())

    def reachable(self, markup):
        (self.root / "index.html").write_text(markup, encoding="utf-8")
        return fonts.fa_reachable(self.root)

    def test_theme_icons_in_html(self):
        used = self.reachable('<a class="icon-home"></a><i class="fa fa-github"></i>')
        self.assertIn(0xF015, used)
        self.assertIn(0xF09B, used)
        self.assertNotIn(0xF135, used)  # unused .fa-rocket rule must not count

    def test_new_theme_icon_and_external_links_are_reported(self):
        for markup, codepoint in [
            ('<i class="fa fa-rocket"></i>', 0xF135),
            ('<div class="rst-content style-external-links"><a class="reference external" href="https://example.org">link</a></div>', 0xF08E),
        ]:
            with self.subTest(markup=markup):
                self.assertIn(codepoint, self.reachable(markup))
                self.assertNotIn(codepoint, fonts.subset.parse_unicodes(fonts.FA_UNICODES))

    def test_raw_private_use_text_is_reported_but_code_is_ignored(self):
        used = self.reachable('<p>&#xf023;</p><pre>\uf135</pre><code>\uf08e</code>')
        self.assertIn(0xF023, used)
        self.assertNotIn(0xF135, used)
        self.assertNotIn(0xF08E, used)

    def test_check_rejects_missing_icons_in_built_pages(self):
        for name in fonts.FONTS + [fonts.FA]:
            target = self.root / "_static/css/fonts" / f"{name}.woff2"
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(fonts.OUT / target.name, target)
        for markup, missing in [
            ('<a class="icon-home"></a>', None),
            ('<i class="fa fa-rocket"></i>', "U+F135"),
            ("<i class='fa fa-rocket'></i>", "U+F135"),
            ('<i class=fa-rocket></i>', "U+F135"),
            ('<div class="rst-content style-external-links"><a class="reference external">link</a></div>', "U+F08E"),
            ('<p>&#xf023;</p>', "U+F023"),
        ]:
            with self.subTest(markup=markup):
                (self.root / "index.html").write_text(markup, encoding="utf-8")
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    result = fonts.check(self.root)
                self.assertEqual(result, int(missing is not None), output.getvalue())
                if missing:
                    self.assertIn(missing, output.getvalue())
                    self.assertIn("FA_ICONS", output.getvalue())

    def test_version_menu_classes_in_theme_javascript(self):
        js = fonts.theme_fonts().parent.parent / "js/versions.js_t"
        (self.root / "_static/js/versions.js").write_bytes(js.read_bytes())
        used = self.reachable('<p>page without the legacy version menu</p>')
        self.assertIn(0xF02D, used)
        self.assertIn(0xF0D7, used)


if __name__ == "__main__":
    unittest.main()
