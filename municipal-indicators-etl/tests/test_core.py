import tempfile
import unittest
from pathlib import Path

from indicators.core import normalize_records, query_records, upsert_records


SAMPLE = [{"municipality_id": "3106200", "municipality": "Belo Horizonte", "indicator": "population", "period": "2022", "value": "2315560"}]


class IndicatorETLTests(unittest.TestCase):
    def test_validates_and_normalizes_records(self):
        rows = normalize_records(SAMPLE)
        self.assertEqual(rows[0][0], "3106200")
        self.assertEqual(rows[0][4], 2315560.0)

    def test_rejects_bad_values(self):
        with self.assertRaisesRegex(ValueError, "non-numeric"):
            normalize_records([{**SAMPLE[0], "value": "unknown"}])

    def test_upsert_and_query(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "indicators.sqlite3"
            records = normalize_records(SAMPLE)
            self.assertEqual(upsert_records(database, records), 1)
            self.assertEqual(upsert_records(database, records), 1)
            self.assertEqual(query_records(database, "3106200")[0]["value"], 2315560.0)


if __name__ == "__main__":
    unittest.main()
