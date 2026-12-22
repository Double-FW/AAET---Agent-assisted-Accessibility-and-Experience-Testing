"""Human-readable catalogue coverage, provenance and drift regressions."""
import copy
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest
from unittest.mock import patch

import aaet_rule_descriptions as rules


class RuleDescriptions(unittest.TestCase):
    def test_generated_view_matches_reviewed_inputs(self):
        rules.check()
        self.assertEqual(rules.render(), (rules.ROOT / rules.OUTPUT).read_text(encoding="utf-8"))

    def test_exact_once_inventory_and_section_status(self):
        text = rules.render()
        registry = rules.read(rules.ROOT, rules.SOURCES[0])["records"]
        manifest = rules.read(rules.ROOT, rules.SOURCES[3])["operations"]
        expected = {row["id"]: row for row in registry}
        section = split = None
        seen = []
        operations = []
        for line in text.splitlines():
            if line.startswith("## "):
                section = line[3:]
            if line.startswith("### "):
                split = line[4:]
            match = re.match(r"^\| \[([^]]+)\]\(", line)
            if not match:
                continue
            key = match.group(1)
            if section == "Future integration operations":
                operations.append(key)
                continue
            record = expected[key]
            seen.append(key)
            self.assertEqual(section, "Executable tests" if record["executable"] else "Proposed tests")
            if record["executable"]:
                self.assertEqual(split, next(p[1] for p in rules.PILOTS if p[0] == record["suite"]))
            else:
                self.assertEqual(split, rules.PRINCIPLES[key[0]])
        self.assertCountEqual(seen, expected.keys())
        self.assertCountEqual(operations, [op["name"] for op in manifest])
        self.assertEqual(len(seen), len(expected))
        self.assertEqual(len(operations), len(manifest))
        self.assertEqual(sum(row["executable"] for row in registry), len(rules.read(rules.ROOT, rules.SOURCES[1])["definitions"]))

    def test_link_validation_rejects_wrong_file_and_anchor(self):
        for bad in ("[link](does-not-exist.md)", "[link](README.md#not-a-real-heading)", "[link](#absent)"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rules.validate_links(rules.ROOT, bad)

    def test_source_drift_requires_review_even_on_whitespace_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in (*rules.SOURCES, rules.EDITORIAL):
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(rules.ROOT / path, dest)
            path = root / rules.SOURCES[0]
            path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "review editorial"):
                rules.render(root)

    def test_missing_extra_or_non_plain_editorial_rows_fail(self):
        data = rules.read(rules.ROOT, rules.EDITORIAL)["rules"]
        fields = ("description", "why_it_matters", "evidence")
        for mutant in ("missing", "extra", "unsafe_field", "markdown_cell"):
            with self.subTest(mutant=mutant):
                altered = copy.deepcopy(data)
                first = next(iter(altered))
                if mutant == "missing":
                    del altered[first]
                elif mutant == "extra":
                    altered["FAKE"] = altered[first]
                elif mutant == "unsafe_field":
                    altered[first]["expected_answer"] = "not eligible"
                else:
                    altered[first]["description"] = "injected | column"
                with self.assertRaises(ValueError):
                    rules.check_editorial(altered, data, fields)

    def test_duplicate_json_key_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            json.loads('{"a": 1, "a": 2}', object_pairs_hook=rules.unique_object)

    def test_stale_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / rules.OUTPUT).write_text("Hand-edited catalogue", encoding="utf-8")
            with patch.object(rules, "render", return_value="Expected catalogue"):
                with self.assertRaisesRegex(ValueError, "stale"):
                    rules.check(root)

    def test_view_and_editorial_are_not_ingestion_or_assessed_model_inputs(self):
        for name in ("rag-review", "agent-assistance", "test-manager", "evaluator"):
            profile = rules.read(rules.ROOT, "release/" + name + ".json")
            self.assertFalse(profile["assessment_model_allowed"])
            paths = {asset["path"] for asset in profile["assets"]}
            self.assertNotIn(rules.OUTPUT, paths)
            self.assertNotIn(rules.EDITORIAL, paths)
        self.assertFalse(rules.read(rules.ROOT, "release/rag-review.json")["default_retrieval"])


if __name__ == "__main__":
    unittest.main()
