"""Regression tests for the LLM wiki's lint CLI."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


LINT = Path(__file__).resolve().parents[1] / "skills/llm-wiki/scripts/lint.py"


class WikiLintTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, name, content=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def lint(self, *args):
        return subprocess.check_output(
            [sys.executable, str(LINT), *args], cwd=self.root, text=True, encoding="utf-8"
        ).strip()

    def test_stale_qualified_raw_link_does_not_count_as_ingested(self):
        self.write("raw/notes/example.md")
        self.write("wiki/sources/src-example.md", 'raw: "[[raw/articles/example]]"\n')

        self.assertEqual(self.lint("--uningested"), "raw/notes/example.md")
        self.assertIn(
            ["wiki/sources/src-example.md", "raw/articles/example"],
            json.loads(self.lint("--json"))["broken_links"],
        )

    def test_existing_full_and_shortened_paths_resolve(self):
        self.write("raw/notes/first.md")
        self.write("raw/notes/second.md")
        self.write("raw/papers/third.pdf")
        self.write("raw/notes/fourth.md")
        self.write("wiki/sources/src-first.md", 'raw: "[[raw/notes/first]]"\n')
        self.write("wiki/sources/src-second.md", 'raw: "[[notes/second.md]]"\n')
        self.write("wiki/sources/src-third.md", 'raw: "[[third.pdf]]"\n')
        self.write("wiki/sources/src-fourth.md", 'raw: "[[fourth.md]]"\n')

        self.assertEqual(self.lint("--uningested"), "nothing to ingest")
        self.assertEqual(json.loads(self.lint("--json"))["broken_links"], [])

    def test_ambiguous_shortened_path_does_not_pick_arbitrary_file(self):
        self.write("raw/notes/example.md")
        self.write("raw/archive/notes/example.md")
        self.write("wiki/sources/src-example.md", 'raw: "[[notes/example]]"\n')

        self.assertEqual(
            self.lint("--uningested").splitlines(),
            ["raw/archive/notes/example.md", "raw/notes/example.md"],
        )
        self.assertIn(
            ["wiki/sources/src-example.md", "notes/example"],
            json.loads(self.lint("--json"))["broken_links"],
        )

    def test_markdown_suffix_removed_only_from_markdown_files(self):
        self.write("raw/papers/example.md.pdf")
        self.write("wiki/sources/src-example.md", 'raw: "[[raw/papers/example]]"\n')

        self.assertEqual(self.lint("--uningested"), "raw/papers/example.md.pdf")
        self.assertIn(
            ["wiki/sources/src-example.md", "raw/papers/example"],
            json.loads(self.lint("--json"))["broken_links"],
        )


if __name__ == "__main__":
    unittest.main()
