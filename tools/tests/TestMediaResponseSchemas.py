#!/usr/bin/env python3
"""Unit checks for the pinned media response schema compiler (stdlib only)."""
import ast
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from GenerateMediaRequestSchemas import PIN, VerifyPinnedSources
from GenerateMediaResponseSchemas import ResponseGenerator, Roots

class ResponseSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.upstream=Path(self.temp.name)
        self.types=self.upstream/"src/openai/types"
        self.types.mkdir(parents=True)
        self.generator=ResponseGenerator(self.upstream)

    def tearDown(self):
        self.temp.cleanup()

    def Write(self,module,source):
        path=self.types/(module+".py")
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(source,encoding="utf-8")

    def test_roots_cover_all_non_request_public_exports(self):
        names=[kind for kind,_,_ in Roots]
        self.assertEqual(len(names),47)
        self.assertEqual(len(set(names)),47)
        self.assertNotIn("ImageInputReferenceParam",names)
        self.assertIn("FileContent",names)
        self.assertIn("TranscriptionCreateResponse",names)
        self.assertIn("ImageEditStreamEvent",names)

    def test_same_package_and_parent_relative_aliases_follow_explicit_import(self):
        self.Write("shared","Alias = Literal['root']")
        self.Write("audio/leaf","from ..shared import Alias\nLocal = Alias")
        self.Write("audio/top","from .leaf import Local as Wire\nModel = Optional[Wire]")
        module,node=self.generator.Symbol("audio/top","Model")
        shape=self.generator.Node(module,node)
        self.assertIn(r'\"root\"',shape)
        self.assertIn(".Null",shape)
        self.assertEqual(set(self.generator.hashes),{"shared","audio/leaf","audio/top"})

    def test_dictionary_value_schema_and_nonstring_key_rejection(self):
        good=ast.parse("Optional[Dict[str, Literal['allowed']]]",mode="eval").body
        self.assertIn(".Dictionary {item:",self.generator.Node("dummy",good))
        bad=ast.parse("Dict[int, str]",mode="eval").body
        with self.assertRaisesRegex(ValueError,"non-string response dictionary key"):
            self.generator.Node("dummy",bad)

    def test_required_nullable_and_literal_follow_canonical_ast(self):
        self.Write("record","class Record(BaseModel):\n    required: str\n    nullable: Optional[bool] = None\n    tag: Literal['exact']")
        module,node=self.generator.Symbol("record","Record")
        rule=self.generator.Node(module,node)
        self.assertIn('name:"required",required:true,rule:.Text',rule)
        self.assertIn('name:"nullable",required:false,rule:.Alternative',rule)
        self.assertIn(".Boolean, .Null",rule)
        self.assertIn('name:"tag",required:true,rule:.Literal',rule)

    def test_unmapped_source_import_rejected_without_guessing(self):
        self.Write("fake","from .missing import Unknown\nModel = Unknown")
        self.Write("other","Unknown = str")
        module,node=self.generator.Symbol("fake","Model")
        with self.assertRaisesRegex(ValueError,"unmapped canonical response type"):
            self.generator.Node(module,node)

    def test_reviewed_source_hash_guard(self):
        self.Write("record","Record = str")
        self.generator.Symbol("record","Record")
        hashes=self.generator.hashes
        index={"pinnedOpenaiPython":PIN,"sourceHashes":{"src/openai/types/record.py":hashes["record"]}}
        VerifyPinnedSources(index,hashes)
        index["sourceHashes"]["src/openai/types/record.py"]="wrong"
        with self.assertRaisesRegex(ValueError,"canonical request source hash differs"):
            VerifyPinnedSources(index,hashes)

if __name__=="__main__":
    unittest.main()
