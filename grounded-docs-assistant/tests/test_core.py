import tempfile
import unittest
from pathlib import Path

from grounded_assistant.core import answer_question, ingest_directory, retrieve, split_into_chunks


class GroundedAssistantTests(unittest.TestCase):
    def test_chunks_long_text(self):
        chunks = split_into_chunks("alpha " * 400, max_chars=100)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 100 for chunk in chunks))

    def test_ingestion_is_idempotent_and_answers_with_source(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            docs = root / "docs"
            docs.mkdir()
            (docs / "guide.md").write_text("Access recovery\n\nTo reset your password, open account settings and choose reset password.", encoding="utf-8")
            database = root / "knowledge.sqlite3"
            self.assertEqual(ingest_directory(docs, database), 1)
            self.assertEqual(ingest_directory(docs, database), 0)
            results = retrieve("How can I reset my password?", database)
            self.assertEqual(results[0]["source"], "guide.md")
            answer = answer_question("How can I reset my password?", database)
            self.assertIn("reset password", str(answer["answer"]))
            self.assertEqual(answer["sources"][0]["source"], "guide.md")

    def test_returns_no_evidence_for_unrelated_question(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            docs = root / "docs"
            docs.mkdir()
            (docs / "guide.txt").write_text("Reset your account password.", encoding="utf-8")
            database = root / "knowledge.sqlite3"
            ingest_directory(docs, database)
            answer = answer_question("What is the weather on Mars?", database)
            self.assertEqual(answer["sources"], [])


if __name__ == "__main__":
    unittest.main()
