import unittest
from pathlib import Path


class TestUIStatic(unittest.TestCase):
    def test_index_has_no_output_json_panel(self):
        index = Path("public/index.html").read_text(encoding="utf-8", errors="replace")
        self.assertNotIn("Output JSON", index)

    def test_download_button_exists(self):
        index = Path("public/index.html").read_text(encoding="utf-8", errors="replace")
        self.assertIn("id=\"download\"", index)

