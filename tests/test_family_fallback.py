import unittest
from html.parser import HTMLParser
from pathlib import Path


class FallbackParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fallbacks = []
        self._active = None
        self._depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and attrs.get("role") == "img":
            self._active = {
                "aria_label": attrs.get("aria-label", ""),
                "text": "",
            }
            self.fallbacks.append(self._active)
            self._depth = 1
        elif tag == "div" and self._active is not None:
            self._depth += 1

    def handle_data(self, data):
        if self._active is not None:
            self._active["text"] += data

    def handle_endtag(self, tag):
        if tag == "div" and self._active is not None:
            self._depth -= 1
            if self._depth == 0:
                self._active = None


class FamilyFallbackTests(unittest.TestCase):
    def test_parser_keeps_text_after_nested_div_elements(self):
        parser = FallbackParser()
        parser.feed('<div role="img" aria-label="Preview">before<div>inside</div>after</div>')
        self.assertEqual(len(parser.fallbacks), 1)
        self.assertEqual(parser.fallbacks[0]["text"], "beforeinsideafter")

    def test_family_preview_uses_accessible_local_fallback(self):
        html = (Path(__file__).parents[1] / "index.html").read_text(encoding="utf-8")
        parser = FallbackParser()
        parser.feed(html)
        self.assertEqual(len(parser.fallbacks), 1)
        fallback = parser.fallbacks[0]
        self.assertTrue(fallback["aria_label"].strip())
        self.assertIn("Family photo preview unavailable", fallback["text"])
        self.assertNotIn('src="https://githubusercontent.com"', html)


if __name__ == "__main__":
    unittest.main()
