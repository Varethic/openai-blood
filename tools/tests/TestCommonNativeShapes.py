"""Mutation regressions for the Common native codec source auditor."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from AuditCommonNativeShapes import NativeSource, CheckRecord, CheckLiteral, CheckUnion, CheckTransparent


class CommonNativeShapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = NativeSource.Read(ROOT)
        catalog = json.loads((ROOT / "docs/CommonTypedAI.json").read_text(encoding="utf-8"))
        cls.rows = {row["blood"]: row for row in catalog["models"] + catalog["reusedModels"]}

    def Mutate(self, block, old, new):
        self.assertEqual(block.count(old), 1)
        self.assertEqual(self.native.source.count(block), 1)
        return NativeSource(self.native.source.replace(block, block.replace(old, new, 1), 1))

    def testActualRequestWireAndThreeStates(self):
        row = self.rows["CommonTypedCompletionCreateParamsNonStreaming"]
        counts = CheckRecord(self.native, row)
        self.assertGreater(counts["optionalNullableRequestAdapters"], 0)
        self.assertGreater(counts["optionalNonNullRequestGuards"], 0)
        self.assertEqual(counts["privateWireRecords"], 1)

    def testWireAliasDrift(self):
        name = "CommonTypedCompletionCreateParamsNonStreaming"
        changed = self.Mutate(self.native.Block("struct", name + "Wire", "priv"),
                              'rename: "frequency_penalty"', 'rename: "wrong_frequency"')
        with self.assertRaisesRegex(ValueError, "field/alias/type mismatch"):
            CheckRecord(changed, self.rows[name])

    def testNativeFieldTypeDrift(self):
        name = "CommonTypedCompletionCreateParamsNonStreaming"
        changed = self.Mutate(self.native.Block("struct", name),
                              "pub frequencyPenalty: DataOptionalField<f64>",
                              "pub frequencyPenalty: DataOptionalField<i64>")
        with self.assertRaisesRegex(ValueError, "field/alias/type mismatch"):
            CheckRecord(changed, self.rows[name])

    def testExplicitNullGuardDrift(self):
        name = "CommonTypedCompletionCreateParamsNonStreaming"
        changed = self.Mutate(self.native.Codec(name), 'obj.get_view("function_call")', 'obj.get_view("wrong")')
        with self.assertRaisesRegex(ValueError, "null rejection missing"):
            CheckRecord(changed, self.rows[name])

    def testNullableDecodeAdapterDrift(self):
        name = "CommonTypedCompletionCreateParamsNonStreaming"
        changed = self.Mutate(self.native.Codec(name), 'ReadDataField<f64>(obj, "frequency_penalty")',
                              'ReadDataField<f64>(obj, "wrong")')
        with self.assertRaisesRegex(ValueError, "Three-state nullable request"):
            CheckRecord(changed, self.rows[name])

    def testLiteralDecodeDrift(self):
        name = "CommonTypedCompletionCreateParamsNonStreamingStream"
        CheckLiteral(self.native, self.rows[name])
        changed = self.Mutate(self.native.Codec(name), 'value.as_bool() == .Some(false)',
                              'value.as_bool() == .Some(true)')
        with self.assertRaisesRegex(ValueError, "literal codec mismatch"):
            CheckLiteral(changed, self.rows[name])

    def testDiscriminantDrift(self):
        name = "CommonTypedModerationMultiModalInputParam"
        CheckUnion(self.native, self.rows[name])
        changed = self.Mutate(self.native.Codec(name), 'kind == .Some("image_url")',
                              'kind == .Some("wrong")')
        with self.assertRaisesRegex(ValueError, "discriminator mismatch"):
            CheckUnion(changed, self.rows[name])

    def testUnionArmTypeDrift(self):
        name = "CommonTypedModerationMultiModalInputParam"
        changed = self.Mutate(self.native.Block("enum", name),
                              "ModerationImageURLInputParam(CommonTypedModerationImageURLInputParam)",
                              "ModerationImageURLInputParam(CommonTypedModerationTextInputParam)")
        with self.assertRaisesRegex(ValueError, "arm name/type/order mismatch"):
            CheckUnion(changed, self.rows[name])

    def testTransparentTypeDrift(self):
        name = "CommonTypedMetadata"
        CheckTransparent(self.native, self.rows[name])
        block = self.native.Block("struct", name)
        self.assertEqual(block.strip(), "pub value: Map<str, str>")
        changed = NativeSource(self.native.source.replace(
            "pub struct CommonTypedMetadata {" + block,
            "pub struct CommonTypedMetadata {" + block.replace("Map<str, str>", "Map<str, i64>"), 1))
        with self.assertRaisesRegex(ValueError, "Transparent wrapper mismatch"):
            CheckTransparent(changed, self.rows[name])


if __name__ == "__main__":
    unittest.main()
