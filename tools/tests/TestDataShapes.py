#!/usr/bin/env python3
"""Offline unit checks for the auditor itself; run with python -B tools/tests/TestDataShapes.py."""
from __future__ import annotations

import contextlib
import io
import json
import importlib.util
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.dont_write_bytecode = True
script = Path(__file__).resolve().parents[1] / "AuditDataShapes.py"
spec = importlib.util.spec_from_file_location("audit_data_shapes", script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DataShapeAuditTest(unittest.TestCase):
    def test_cli_distinguishes_baseline_drift_from_shape_mismatch(self):
        command = ["--python-sdk", "unused", "--blood-sdk", "unused", "--json"]
        result = {"pinned_inputs_match": False, "all_mapped_fields_match": True}
        with mock.patch.object(module, "analyze", return_value=result):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(module.main(command), 1)
            self.assertFalse(json.loads(out.getvalue())["pinned_inputs_match"])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(module.main(command + ["--allow-upstream-change"]), 0)
                result["all_mapped_fields_match"] = False
                self.assertEqual(module.main(command + ["--allow-upstream-change"]), 1)

    def test_cli_reports_unreadable_inputs_as_error_not_as_parity(self):
        with mock.patch.object(module, "analyze", side_effect=module.AuditError("cannot read input")):
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(module.main(["--python-sdk", "unused", "--blood-sdk", "unused"]), 2)
            self.assertIn("Cannot audit:", err.getvalue())

    def test_symlinks_cannot_redirect_the_auditor_outside_checkout(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = base / "checkout"
            root.mkdir()
            (base / "outside").write_text("should not be read", encoding="utf-8")
            try:
                (root / "source.py").symlink_to(base / "outside")
            except (NotImplementedError, OSError):
                self.skipTest("symlinks unavailable on this host")
            with self.assertRaises(module.AuditError):
                module.read_known(root, "source.py")

    def test_compiled_source_is_never_imported(self):
        src = 'raise RuntimeError("must not execute")\nclass Item(BaseModel):\n    id: str\n'
        self.assertEqual(module.py_fields(src, "item"), {"id"})

    def test_serialization_alias_on_default_and_annotation(self):
        src = ('class Item(BaseModel):\n'
               '    api_map: dict = FieldInfo(alias="map")\n'
               '    schema_: Annotated[dict, PropertyInfo(alias="schema")]\n')
        self.assertEqual(module.py_fields(src, "item"), {"map", "schema"})

    def test_nested_item_annotation_does_not_rename_parent_member(self):
        src = 'class Item(TypedDict):\n values: Required[List[Annotated[int, PropertyInfo(alias="nested")]]]\n'
        self.assertEqual(module.py_fields(src, "item"), {"values"})

    def test_ambiguous_or_dynamic_alias_fails_closed(self):
        src = ('class Item(BaseModel):\n    key: Annotated[str, PropertyInfo(alias="a")]'
               ' = FieldInfo(alias="b")\n')
        with self.assertRaises(module.AuditError):
            module.py_fields(src, "item")
        with self.assertRaises(module.AuditError):
            module.py_fields('class Item(BaseModel):\n a: str = FieldInfo(alias=alias_fn())', "item")

    def test_renamed_blood_members_are_wire_fields_not_camelcase(self):
        src = 'namespace test\npub struct Item {\n @std.Json(omit_empty, rename: "model_name")\n pub runModelName: str\n pub count: i64\n}\n'
        self.assertEqual(module.blood_fields(src), {"Item": {"model_name", "count"}})

    def test_unrecognized_blood_and_inherited_python_shapes_fail_closed(self):
        with self.assertRaises(module.AuditError):
            module.blood_fields("pub struct Item {\n future: syntax\n}\n")
        with self.assertRaises(module.AuditError):
            module.py_fields("class Item(OtherBase):\n item: str\n", "item")

    def test_external_id_requires_matching_encoded_path_not_just_a_parameter(self):
        route = "/things/$itemIdSegment"
        op = ('pub fn Thing(itemId: str) -> DataOperation<T> fails { SdkError } {\n'
              '    let itemIdSegment = EncodePathSegment(itemId)?\n'
              '    let path: str = "/things/$itemIdSegment"\n'
              '    NewDataOperation<T>(http.Method.Get, path, [], .None, [])?\n}\n')
        mapping = {("ThingQuery", "item_id"): ("Thing", "itemId", route)}
        row = module.compare("request", "thing", "ThingQuery", {"item_id", "limit"}, {"limit"}, op, mapping)
        self.assertEqual(row["path_fields"], ["item_id"])
        for changed in [op.replace("EncodePathSegment", "NoEncoding"), op.replace(route, "/others/$itemIdSegment"),
                        op.replace("Get, path,", 'Get, "/wrong",')]:
            row = module.compare("request", "thing", "ThingQuery", {"item_id"}, set(), changed, mapping)
            self.assertEqual(row["missing"], ["item_id"])

    def test_changes_report_missing_and_unexpected_deterministically(self):
        row = module.compare("response", "result", "Result", {"new", "kept"}, {"old", "kept"}, "", {})
        self.assertEqual((row["missing"], row["extra"]), (["new"], ["old"]))

    def test_nested_class_selection_does_not_match_outer_class(self):
        src = 'class Result(BaseModel):\n id: str\nclass Meta(BaseModel):\n items: int\n'
        self.assertEqual(module.py_fields(src, "result", "Meta"), {"items"})

    def test_sha_is_order_independent_and_covers_path_and_content(self):
        self.assertEqual(module.fingerprint({"x": "one", "y": "two"}), module.fingerprint({"y": "two", "x": "one"}))
        self.assertNotEqual(module.fingerprint({"x": "one"}), module.fingerprint({"x": "two"}))
        self.assertNotEqual(module.fingerprint({"x": "one"}), module.fingerprint({"y": "one"}))

    def test_explicit_reader_normalizes_crlf_and_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "source.py").write_bytes(b"a\r\nb\r\n")
            self.assertEqual(module.read_known(root, "source.py"), "a\nb\n")
            with self.assertRaises(module.AuditError):
                module.read_known(root, "../source.py")
            with self.assertRaises(module.AuditError):
                module.read_known(root, ".git/config")

    def test_different_source_never_executes_default_or_inherited_code(self):
        source = "class Item(BaseModel):\n    key: str = side_effect()\n"
        self.assertEqual(module.py_fields(source, "item"), {"key"})
        with self.assertRaises(module.AuditError):
            module.py_fields("Alias = str", "alias")


if __name__ == "__main__":
    unittest.main()
