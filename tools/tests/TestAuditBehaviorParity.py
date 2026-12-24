#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import tempfile
import unittest
import json

spec = importlib.util.spec_from_file_location("behaviorAudit", Path(__file__).resolve().parents[1] / "AuditBehaviorParity.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestAuditBehaviorParity(unittest.TestCase):
    def setUp(self):
        self.ids = [f"tests/test_fixture.py::test_{x}" for x in "abcdef"]
        self.inventory = {name: {"file": "tests/test_fixture.py", "mode": "sync", "parametrized": False, "line": i + 1}
                          for i, name in enumerate(self.ids)}
        self.files = {"src/openai/example.py"}
        self.blood = {"Fixture": {"tests/Fixture.blood::Fixture"},
                      "Ambiguous": {"tests/Fixture.blood::Fixture", "tests/Other.blood::Fixture"}}

    def Row(self, index, status, references=None):
        return {"upstream": self.ids[index], "status": status, "bloodTests": references or [],
                "evidence": "Material assertions reviewed", "limitations": "Explicitly scoped", "sources": ["src/openai/example.py"]}

    def testExactStatusAndFloor(self):
        reviewed = audit.Normalize([self.Row(0, "verified-equivalent", ["Fixture"]), self.Row(1, "verified-alternate", ["Fixture"]), self.Row(2, "partial"), self.Row(3, "N/A"), self.Row(4, "partial", ["Fixture"])], self.inventory, self.files, self.blood)
        score = audit.Summarize(self.inventory, reviewed)["overall"]
        self.assertEqual(score["total"], 6)
        self.assertEqual(score["reviewed"], 5)
        self.assertEqual(score["not-reviewed"], 1)
        self.assertEqual(score["applicableOrUnknown"], 5)
        self.assertEqual(score["strictVerifiedPercent"], 20)
        self.assertEqual(score["verifiedIncludingAlternatePercent"], 40)
        self.assertEqual(score["partial"], 2)
        self.assertEqual(score["partialWithFixtures"], 1)
        self.assertEqual(reviewed[self.ids[0]]["bloodTests"], ["tests/Fixture.blood::Fixture"])

    def testDuplicateAndUnknownIdsRefused(self):
        row = self.Row(0, "partial")
        for rows in ([row, row], [{**row, "upstream": "unknown"}]):
            with self.assertRaises(ValueError):
                audit.Normalize(rows, self.inventory, self.files, self.blood)

    def testVerifiedNeedsActualUnambiguousFixture(self):
        for references in ([], ["Missing"], ["Ambiguous"]):
            with self.assertRaises(ValueError):
                audit.Normalize([self.Row(0, "verified-alternate", references)], self.inventory, self.files, self.blood)

    def testNoUnpinnedEvidence(self):
        row = self.Row(0, "partial", ["Fixture"])
        with self.assertRaises(ValueError):
            audit.Normalize([{**row, "sources": ["unknown.py"]}], self.inventory, self.files, self.blood)

    def testWrongPinAndArchiveRefused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Inventory.json"
            path.write_text(json.dumps({"pin": "wrong", "rows": []}))
            with self.assertRaises(ValueError):
                audit.ReadRows(path)
            with self.assertRaises(ValueError):
                audit.Inventory(path)

    def testSourceCasesRemainSeparate(self):
        row = self.Row(0, "verified-alternate", ["Fixture"])
        row.pop("upstream")
        row["id"] = "SourceFixture"
        cases = audit.NormalizeSourceCases([row], self.files, self.blood)
        self.assertEqual(cases[0]["id"], "SourceFixture")
        self.assertNotIn("upstream", cases[0])
        self.assertEqual(audit.Summarize(self.inventory, {})["overall"]["total"], 6)
        with self.assertRaises(ValueError):
            audit.NormalizeSourceCases([row, row], self.files, self.blood)

    def testExplicitLimitationsRequired(self):
        row = self.Row(0, "partial")
        with self.assertRaises(ValueError):
            audit.Normalize([{**row, "limitations": ""}], self.inventory, self.files, self.blood)


if __name__ == "__main__":
    unittest.main()
