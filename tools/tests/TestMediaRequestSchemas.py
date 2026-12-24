#!/usr/bin/env python3
import ast
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location("mediaRequestGenerator",Path(__file__).resolve().parents[1]/"GenerateMediaRequestSchemas.py")
generatorModule=importlib.util.module_from_spec(spec)
spec.loader.exec_module(generatorModule)

class MediaRequestGeneratorTests(unittest.TestCase):
    def Make(self,source):
        generator=generatorModule.Generator(Path("."))
        generator.trees["fixture"]=ast.parse(source)
        return generator

    def TestRequiredNullableAndNestedLiteralGenerated(self):
        generator=self.Make("""class Inner(TypedDict, total=False):
    kind: Required[Literal['tag']]
class Request(TypedDict, total=False):
    model: Required[str]
    nested: Optional[Inner]
    tags: List[Literal['a','b']]
""")
        path,node=generator.Symbol("fixture","Request")
        rule=generator.Node(path,node)
        self.assertIn('name:"model",required:true,rule:.Text',rule)
        self.assertIn('name:"nested",required:false,rule:.Alternative',rule)
        self.assertIn('name:"kind",required:true,rule:.Literal',rule)
        self.assertIn('name:"tags",required:false,rule:.Array',rule)
        self.assertIn(".Null",rule)

    def TestUnionFileOrReferenceBecomesSeparateAttachmentChoice(self):
        generator=self.Make("""class Ref(TypedDict, total=False):
    id: Required[str]
Input = Union[FileTypes, Ref]
""")
        path,node=generator.Symbol("fixture","Input")
        rule=generator.Node(path,node)
        self.assertIn(".Alternative {choices:[.Attachment, .Object",rule)
        self.assertIn('name:"id",required:true,rule:.Text',rule)
        encoded=generator.Node("fixture",ast.parse("SequenceNotStr[FileTypes]",mode="eval").body)
        self.assertEqual(encoded,".Array {item:[.Attachment]}")

    def TestOpenStringUnionPreservesForwardCompatibleValues(self):
        generator=self.Make("")
        rule=generator.Node("fixture",ast.parse("Union[str, Literal['known']]",mode="eval").body)
        self.assertIn(".Text",rule)
        self.assertIn(".Literal",rule)

    def TestUnknownCanonicalTypeIsRefusedInsteadOfAnyFallback(self):
        generator=self.Make("")
        with self.assertRaisesRegex(ValueError,"unmapped canonical request type"):
            generator.Node("fixture",ast.parse("UnexpectedType",mode="eval").body)

    def TestReviewedSourceHashGuard(self):
        manifest={"pinnedOpenaiPython":generatorModule.PIN,"sourceHashes":{"src/openai/types/mock.py":"fingerprint"}}
        generatorModule.VerifyPinnedSources(manifest,{"mock":"fingerprint"})
        with self.assertRaisesRegex(ValueError,"source hash differs"):
            generatorModule.VerifyPinnedSources(manifest,{"mock":"changed"})
        with self.assertRaisesRegex(ValueError,"pin differs"):
            generatorModule.VerifyPinnedSources({"pinnedOpenaiPython":"other"},{})

    def TestTwentyThreeRequestRootsAreUnique(self):
        kinds=[row[0] for row in generatorModule.Roots]
        self.assertEqual(len(kinds),23)
        self.assertEqual(len(set(kinds)),23)

if __name__=="__main__":
    loader=unittest.TestLoader()
    loader.testMethodPrefix="Test"
    result=unittest.TextTestRunner(verbosity=2).run(loader.loadTestsFromTestCase(MediaRequestGeneratorTests))
    raise SystemExit(not result.wasSuccessful())
