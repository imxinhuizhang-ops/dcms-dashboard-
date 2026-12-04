from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import unittest

from dashboard import area_history, render_dashboard, source_link
from dashboard_data import load_outturn


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.targets = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.targets.append(urlsplit(attrs["href"]))


class DashboardTests(unittest.TestCase):
    def test_rendered_overview_and_sources(self):
        records = load_outturn()
        html = render_dashboard(records, "Finance & Planning")
        for text in (
            "Finance &amp; Planning", "£8,190.181m", "£7,898.681m", "£7,640.037m",
            "£8,484.603m", "Unexplained difference", "Restated to the post-transfer",
            "Definitions", "Current source", "Prior source",
        ):
            self.assertIn(text, html)
        targets = Links(html).targets
        self.assertTrue(targets)
        for link in targets:
            self.assertEqual(link.scheme, "file")
            self.assertTrue(Path(unquote(link.path)).is_file())
        for key, folio, physical in (
            (("Total outturn (restated)", "2022-23"), 98, 98),
            (("Total outturn", "2024-25"), 97, 96),
            (("Heritage", "2024-25"), 10, 9),
        ):
            citation = source_link(records[key])
            self.assertIn(f"p. {folio}", citation)
            self.assertEqual(Links(citation).targets[0].fragment, f"page={physical}")

    def test_area_history_keeps_a_missing_middle_year(self):
        records = load_outturn()
        records["Heritage", "2023-24"]["amount_m"] = ""
        html = area_history(records)
        panel = html.split("<summary>Heritage</summary>", 1)[1].split("</details>", 1)[0]
        self.assertIn("Not reported separately", panel)
        self.assertEqual(panel.count("A reported amount is missing."), 2)
        self.assertNotIn("Prior source", panel)
        self.assertIn("<summary>Sports</summary>", html)
