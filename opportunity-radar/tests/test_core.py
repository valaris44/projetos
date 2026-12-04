import tempfile
import unittest
from pathlib import Path

from radar.core import Opportunity, list_opportunities, parse_rss, save_opportunities


class OpportunityRadarTests(unittest.TestCase):
    def test_parses_rss_items_and_ignores_incomplete_items(self):
        xml = b"""<rss><channel><item><title>Python Internship</title><link>https://example.test/1</link><description>Data role</description></item><item><title>Missing link</title></item></channel></rss>"""
        items = parse_rss(xml)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Python Internship")

    def test_upsert_is_idempotent_and_keyword_filter_works(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "radar.sqlite3"
            item = Opportunity("Python Internship", "https://example.test/1", summary="Automation")
            self.assertEqual(save_opportunities(database, [item]), 1)
            self.assertEqual(save_opportunities(database, [item]), 0)
            self.assertEqual(len(list_opportunities(database, "python automation")), 1)
            self.assertEqual(list_opportunities(database, "design"), [])


if __name__ == "__main__":
    unittest.main()
