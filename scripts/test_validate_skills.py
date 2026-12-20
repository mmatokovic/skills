import json
import tempfile
import unittest
from pathlib import Path

from validate_skills import validate


class ValidateSkillsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.skill = self.root / "skills/example"
        self.skill.mkdir(parents=True)
        self.entry = self.skill / "SKILL.md"
        self.entry.write_text(
            "---\nname: example\ndescription: >\n  First line.\n  Second line.\n---\n",
            encoding="utf-8",
        )
        self.catalog = self.root / ".claude-plugin/marketplace.json"
        self.catalog.parent.mkdir()
        self.write_plugins("./skills/example")

    def write_plugins(self, *skills):
        self.catalog.write_text(
            json.dumps({"plugins": [{"name": "example", "source": "./", "skills": skills}]}),
            encoding="utf-8",
        )

    def test_accepts_valid_skill_and_folded_description(self):
        self.assertEqual(validate(self.root), [])

    def test_rejects_mismatched_names_and_non_string_description(self):
        self.entry.write_text(
            "---\nname: different\ndescription: false\n---\n", encoding="utf-8"
        )
        self.assertEqual(len(validate(self.root)), 2)

    def test_rejects_stale_paths_and_unlisted_skills(self):
        self.write_plugins("./skills/old")
        errors = validate(self.root)
        self.assertTrue(any("does not match" in error for error in errors))
        self.assertTrue(any("not listed" in error for error in errors))

    def test_rejects_paths_outside_repository_and_duplicate_listings(self):
        self.write_plugins("./skills/example", "./skills/example", "./../outside")
        errors = validate(self.root)
        self.assertTrue(any("does not match" in error for error in errors))
        self.assertTrue(any("more than once" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
