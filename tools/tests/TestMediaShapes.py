#!/usr/bin/env python3
import ast
import importlib.util
from pathlib import Path
import unittest

modulePath = Path(__file__).resolve().parents[1] / "AuditMediaShapes.py"
spec = importlib.util.spec_from_file_location("mediaAudit", modulePath)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class MediaShapeTests(unittest.TestCase):
    def TestTypedDictInheritedRequiredAndNullable(self):
        tree = ast.parse("""class Base(TypedDict, total=False):
    key: Required[str]
    optional: Optional[str]
class Next(Base, total=False):
    stream: Required[Literal[True]]
""")
        record = audit.SourceFields(tree, tree.body[1])
        self.assertEqual(set(record), {"key", "optional", "stream"})
        self.assertEqual((record["key"][1],record["key"][2]), (True,False))
        self.assertEqual((record["optional"][1],record["optional"][2]), (False,True))
        self.assertEqual((record["stream"][1],record["stream"][2]), (True,False))

    def TestAliasLiteralAndOpenUnionDetection(self):
        getAlias = lambda path, name: ast.parse("VideoModel = Union[str, Literal['a','b']]").body[0].value
        values, openUnion = audit.LiteralInfo(ast.parse("VideoModel",mode="eval").body,getAlias)
        self.assertEqual(values, ["a","b"])
        self.assertTrue(openUnion)
        values, openUnion = audit.LiteralInfo(ast.parse("Optional[Literal['yes','no']]",mode="eval").body,getAlias)
        self.assertEqual(values,["yes","no"])
        self.assertFalse(openUnion)

    def TestRecordAliasesAndOptionRequiredness(self):
        declarations = {"Thing":("struct",'''
    @std.Json(rename:"wire_id")
    pub id:str
    @std.Json(rename:"optional_value",omit_empty)
    pub optional: Option<Vec<str>> = .None
''',"src/Thing.blood")}
        fields, path = audit.BloodFields(declarations,"Thing")
        self.assertEqual(path,"src/Thing.blood")
        self.assertEqual(fields["wire_id"],{"member":"id","type":"str","required":True})
        self.assertFalse(fields["optional_value"]["required"])
        self.assertEqual(fields["optional_value"]["type"],"Option<Vec<str>>")

    def TestTaggedBranchAddsExactDiscriminator(self):
        declarations = {"Variant":("enum",'''
    @std.Json(rename:"a")
    First {
        @std.Json(rename:"wire_name") name:str,
        @std.Json(omit_empty) data:Option<Vec<str>> = .None,
    },
    @std.Json(rename:"b") Second {other:bool},
''',"src/Variant.blood")}
        fields,_ = audit.BloodFields(declarations,"Variant.First")
        self.assertEqual(fields["type"]["type"],"literal:a")
        self.assertEqual(set(fields),{"type","wire_name","data"})
        self.assertFalse(fields["data"]["required"])

    def TestDuplicateWireNamesRejected(self):
        declarations={"Thing":("struct",'''
    @std.Json(rename:"same") pub id:str
    @std.Json(rename:"same") pub name:str
''',"source")}
        with self.assertRaisesRegex(ValueError,"duplicate wire member"):
            audit.BloodFields(declarations,"Thing")

    def TestShapeFamilyDistinguishesBoundedIntegerAndLiteral(self):
        self.assertEqual(audit.CompareShape("integer","u64",{}),"boundedInteger")
        self.assertEqual(audit.CompareShape("literal","str",{}),"openString")
        self.assertEqual(audit.CompareShape("map","Option<Map<str,str>>",{}),"map")
        self.assertEqual(audit.CompareShape("sequence","Vec<str>",{}),"sequence")

if __name__ == "__main__":
    loader = unittest.TestLoader()
    loader.testMethodPrefix = "Test"
    suite = loader.loadTestsFromTestCase(MediaShapeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
