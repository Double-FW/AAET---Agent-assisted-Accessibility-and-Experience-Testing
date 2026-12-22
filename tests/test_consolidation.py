import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import aaet
import aaet_registry as registry

class Consolidation(unittest.TestCase):
    def test_registry_complete_and_scoped(self):
        data = registry.build()
        self.assertEqual(data["counts"], {"0.1": 24, "0.2": 12, "0.3": 51})
        self.assertEqual(len({r["id"] for r in data["records"]}), 87)
        self.assertEqual(registry.serialise(), registry.REGISTRY.read_text())
        inventory = json.loads((registry.ROOT / "RAG Server Documentation/source_selection.json").read_text())
        paths = {s["id"]: s["path"] for s in inventory["sources"]}
        for row in data["records"]:
            loc = row["source"]
            path = registry.ROOT / loc["path"]
            if row["suite"] == "0.3" and row["executable"]:
                self.assertNotIn(loc["source_id"], paths)
                self.assertEqual(paths[row["design"]["source_id"]], row["design"]["path"])
            else:
                self.assertEqual(paths[loc["source_id"]], loc["path"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), loc["sha256"])
            self.assertTrue((registry.ROOT / row["documentation"]).is_file())
            if row["suite"] == "0.3" and not row["executable"]:
                self.assertFalse(row["executable"])
                self.assertEqual(row["status"], "proposal_only")
                self.assertIn(row["id"], path.read_text().splitlines()[loc["line"]-1])
            else:
                self.assertTrue(row["executable"])
        self.assertNotIn("catalogue/test_registry.json", paths.values())
        self.assertNotIn("catalogue/proposal_relationships.json", paths.values())

    def test_native_report_rejects_missing_and_false_success(self):
        report = {"suite": "0.2", "mode": "clean", "agent": "reference-deterministic",
                  "runs": [{"index": 1, "counts": {"PASS": 1},
                            "results": [{"id": "A01", "status": "PASS", "reason": "observed"}]}],
                  "unstable": []}
        self.assertEqual(aaet.validate_native(report, "0.2", "clean", 1, ["A01"]), 0)
        with self.assertRaises(ValueError):
            aaet.validate_native(report, "0.2", "clean", 1, ["A01", "M01"])
        report["runs"][0]["counts"] = {"FAIL": 1}
        with self.assertRaises(ValueError):
            aaet.validate_native(report, "0.2", "clean", 1, ["A01"])

    def test_unavailable_runner_not_pass(self):
        with patch("aaet.subprocess.run", side_effect=OSError):
            report = aaet.run_local(["0.2"], "clean", 1)
        self.assertEqual(report["exit_code"], 2)
        self.assertEqual(report["suites"][0]["execution"], "not_selected")
        self.assertEqual(report["suites"][1]["execution"], "unavailable")
        self.assertEqual(len(report["suites"][1]["not_evaluated"]), 12)
        self.assertNotIn("native_report", report["suites"][1])

    def test_complete_calibration_modes(self):
        for mode, status, code in [("clean", "PASS", 0), ("fault", "FAIL", 1),
                                   ("outage", "INCONCLUSIVE", 2)]:
            with self.subTest(mode=mode):
                report = aaet.run_local(list(aaet.RUNNERS), mode, 1)
                self.assertEqual(report["exit_code"], code)
                for item, count in zip(report["suites"], (24, 12, 7), strict=True):
                    self.assertEqual(item["execution"], "reported")
                    self.assertEqual(item["native_report"]["runs"][0]["counts"], {status: count})
                self.assertEqual(len(report["proposal_ids_not_executable"]), 44)

    def test_catalogue_and_output_guard(self):
        command = [sys.executable, str(registry.ROOT / "aaet.py")]
        result = subprocess.run(command + ["catalogue", "--id", "S20"],
                                capture_output=True, text=True, check=True)
        rows = json.loads(result.stdout)["records"]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["executable"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "previous.json"
            path.write_text("keep")
            result = subprocess.run(command + ["run", "--output", str(path)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(path.read_text(), "keep")

if __name__ == "__main__":
    unittest.main()
