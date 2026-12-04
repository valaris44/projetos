import unittest
from decimal import Decimal

from reconciliation.core import Transaction, parse_document, reconcile


class ReconciliationTests(unittest.TestCase):
    def test_parses_brazilian_decimal_amount(self):
        document = parse_document("Reference: NF-100\nDate: 2026-02-10\nAmount: R$ 1.234,56")
        self.assertEqual(document.amount, Decimal("1234.56"))

    def test_matches_exact_document(self):
        transaction = Transaction("NF-100", "2026-02-10", Decimal("1234.56"))
        report = reconcile([transaction], [("invoice.txt", transaction)])
        self.assertEqual(report[0]["status"], "matched")

    def test_reports_amount_mismatch_and_duplicate_documents(self):
        transaction = Transaction("NF-100", "2026-02-10", Decimal("100.00"))
        other_amount = Transaction("NF-100", "2026-02-10", Decimal("99.00"))
        mismatch = reconcile([transaction], [("invoice.txt", other_amount)])
        duplicate = reconcile([transaction], [("a.txt", transaction), ("b.txt", transaction)])
        self.assertEqual(mismatch[0]["status"], "mismatch")
        self.assertEqual(duplicate[0]["status"], "duplicate_documents")

    def test_rejects_missing_document_fields(self):
        with self.assertRaisesRegex(ValueError, "missing fields"):
            parse_document("Reference: NF-100")


if __name__ == "__main__":
    unittest.main()
