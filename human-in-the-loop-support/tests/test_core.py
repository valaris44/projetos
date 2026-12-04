import tempfile
import unittest
from pathlib import Path

from support_triage.core import classify, review_ticket, submit_ticket


class SupportTriageTests(unittest.TestCase):
    def test_classifies_category_and_priority(self):
        result = classify("Meu acesso está bloqueado e o sistema está parado")
        self.assertEqual(result["category"], "access")
        self.assertEqual(result["priority"], "high")

    def test_submission_requires_human_review_and_can_be_corrected(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "tickets.sqlite3"
            ticket = submit_ticket(database, "Preciso de ajuda com minha fatura", "ticket-1")
            self.assertEqual(ticket["status"], "pending_review")
            self.assertTrue(review_ticket(database, "ticket-1", "billing"))
            self.assertFalse(review_ticket(database, "missing", "billing"))

    def test_rejects_short_messages_and_invalid_review(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "tickets.sqlite3"
            with self.assertRaises(ValueError):
                submit_ticket(database, "oi")
            with self.assertRaises(ValueError):
                review_ticket(database, "id", "unknown")


if __name__ == "__main__":
    unittest.main()
