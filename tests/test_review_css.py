"""storyboard.review_css: an optional HOME/style/review.css restyles the review pages (start, first cut, hook,
storyboard). It is the last thing in their style block, so it wins; its fonts are copied beside the page; without the
file nothing is added."""
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(KIT, "pipeline"))
import storyboard as SB  # noqa: E402
import style as ST  # noqa: E402


class ReviewCss(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home, self.page = os.path.join(t.name, "style"), os.path.join(t.name, "page")
        os.makedirs(self.home)
        os.makedirs(self.page)
        patch = mock.patch.object(ST, "STYLE_DIR", self.home)
        patch.start()
        self.addCleanup(patch.stop)

    def own(self, css):
        with open(os.path.join(self.home, "review.css"), "w", encoding="utf-8") as fh:
            fh.write(css)

    def test_nothing_without_the_file(self):
        self.assertEqual(SB.review_css(self.page), "")
        self.assertEqual(os.listdir(self.page), [])

    def test_the_file_and_its_fonts(self):
        own = "@font-face { font-family: 'Mine'; src: url('fonts/Mine-400.ttf'); }\n:root { --paper: #000; }"
        self.own(own)
        os.makedirs(os.path.join(self.home, "fonts"))
        open(os.path.join(self.home, "fonts", "Mine-400.ttf"), "wb").close()
        self.assertEqual(SB.review_css(self.page), own)
        self.assertTrue(os.path.exists(os.path.join(self.page, "fonts", "Mine-400.ttf")))

    def test_no_fonts_folder_is_fine_and_the_css_cannot_close_the_style_tag(self):
        self.own("/* </STYLE><b>out</b> */")
        self.assertNotIn("</", SB.review_css(self.page))

    def test_every_review_page_ends_its_styles_with_it(self):
        for page in ("start.html", "approval.html", "page.html"):
            with open(os.path.join(KIT, "storyboard", page), encoding="utf-8") as fh:
                self.assertIn("\n__REVIEW__\n</style>", fh.read())


if __name__ == "__main__":
    unittest.main()
