from pathlib import Path
import tempfile
import unittest

from local_research.engine import search_documents, summarize_text


class TestLocalResearch(unittest.TestCase):
    def test_bm25_search_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "mcp.md").write_text(
                "Model Context Protocol enables local-first agents to query documents safely. "
                "BM25 ranking helps retrieve relevant notes offline without subscription costs. "
                "Local tools keep sensitive research private on disk.",
                encoding="utf-8",
            )
            (root / "other.md").write_text("Cooking recipes for fried rice and noodles.", encoding="utf-8")

            results = search_documents(root, "local-first MCP offline")
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0]["path"].endswith("mcp.md"))

            summary = summarize_text((root / "mcp.md").read_text(encoding="utf-8"), max_sentences=2)
            self.assertEqual(summary["sentence_count"], 2)


if __name__ == "__main__":
    unittest.main()
