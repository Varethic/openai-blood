#!/usr/bin/env python3
# Offline source parser tests. No imported SDK code is executed.
from __future__ import annotations

import ast
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode=True
file=Path(__file__).resolve().parents[1]/"GenerateDataContracts.py"
spec=importlib.util.spec_from_file_location("data_contract_generator",file)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TestDataContractGenerator(unittest.TestCase):
    def Catalog(self, source):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        path=root/"src/openai/types/example.py"
        path.parent.mkdir(parents=True)
        path.write_text(source,encoding="utf-8")
        return module.Catalog(root)

    def TestModelFieldAliasAndDefaultPresenceAreSeparate(self):
        catalog=self.Catalog("class Model(BaseModel):\n present: str = FieldInfo(alias='wire')\n optional: Optional[int] = FieldInfo(default=None, alias='maybe')\n")
        rule=catalog.RecordRule(catalog.Resolve("openai.types.example","Model"))
        self.assertEqual([(f["name"],f["required"]) for f in rule["fields"]],[("wire",True),("maybe",False)])
        optional=rule["fields"][1]["rule"]
        self.assertEqual(catalog.rules[optional]["kind"],"union")

    def TestRequiredNullableTypedDictDistinguishesRequiredFromNullability(self):
        catalog=self.Catalog("class Model(TypedDict,total=False):\n a: Required[Optional[str]]\n b: str\n")
        fields=catalog.RecordRule(catalog.Resolve("openai.types.example","Model"))["fields"]
        self.assertTrue(fields[0]["required"])
        union=catalog.rules[fields[0]["rule"]]
        self.assertEqual([catalog.rules[i]["kind"] for i in union["choices"]],["string","null"])
        self.assertFalse(fields[1]["required"])
        self.assertEqual(catalog.rules[fields[1]["rule"]]["kind"],"string")

    def TestInheritedTypedDictFieldsRetainOriginalRequiredness(self):
        catalog=self.Catalog("class Base(TypedDict,total=False):\n name: Required[str]\n extra: str\nclass Child(Base,total=False):\n pass_threshold: float\n")
        fields=catalog.RecordRule(catalog.Resolve("openai.types.example","Child"))["fields"]
        self.assertEqual([(f["name"],f["required"]) for f in fields],[("name",True),("extra",False),("pass_threshold",False)])

    def TestFunctionalTypedDictPreservesReservedKeywords(self):
        source="Reserved=TypedDict('Reserved',{'async':bool},total=False)\nclass Tool(Reserved,total=False):\n name: Required[str]\n"
        catalog=self.Catalog(source)
        rule=catalog.RecordRule(catalog.Resolve("openai.types.example","Tool"))
        self.assertEqual([(f["name"],f["required"])for f in rule["fields"]],[("async",False),("name",True)])
        self.assertEqual(catalog.rules[rule["fields"][0]["rule"]]["kind"],"boolean")

    def TestDefaultFactoryIsOptionalAndEllipsisIsRequired(self):
        catalog=self.Catalog("class Model(BaseModel):\n a: List[str]=Field(default_factory=list)\n b: str=Field(...)\n")
        rule=catalog.RecordRule(catalog.Resolve("openai.types.example","Model"))
        self.assertEqual([f["required"] for f in rule["fields"]],[False,True])

    def TestGeneratorDoesNotExecuteTopLevelCodeAndRefusesUnknownTypes(self):
        catalog=self.Catalog("raise RuntimeError('not execution')\nclass Model(BaseModel):\n a: UnknownType\n")
        with self.assertRaises(module.CatalogError):
            catalog.Resolve("openai.types.example","Model")

    def TestRecursiveAliasesProduceRealReferenceGraphWithoutRecursingForever(self):
        catalog=self.Catalog("Node:TypeAlias=Union[str,'Tree']\nclass Tree(BaseModel):\n children:List[Node]\n")
        node=catalog.Resolve("openai.types.example","Node")
        self.assertEqual(catalog.rules[node]["kind"],"reference")
        union=catalog.rules[catalog.rules[node]["child"]]
        tree=catalog.rules[union["choices"][1]]
        array=catalog.rules[tree["fields"][0]["rule"]]
        self.assertEqual(array["child"],node)

    def TestAliasDoesNotAcceptUnresolvedExternalModule(self):
        catalog=self.Catalog("from some_module import Foreign\nclass Model(BaseModel):\n a:Foreign\n")
        with self.assertRaises(module.CatalogError):
            catalog.Resolve("openai.types.example","Model")

    def TestLiteralSetChangeFailsInsteadOfSilentlyAcceptingUnsupportedKinds(self):
        catalog=self.Catalog("class Model(BaseModel):\n a: Literal[1]\n")
        with self.assertRaises(module.CatalogError):
            catalog.Resolve("openai.types.example","Model")

    def TestNonliteralAndConflictingAliasesFailClosed(self):
        sources=("class Model(BaseModel):\n a: str = FieldInfo(alias=unknown)\n",
                 "class Model(BaseModel):\n a: Annotated[str,PropertyInfo(alias='A')] = FieldInfo(alias='B')\n")
        for source in sources:
            catalog=self.Catalog(source)
            with self.assertRaises(module.CatalogError):
                catalog.Resolve("openai.types.example","Model")

    def TestOpenObjectIsExplicitlyUnconstrainedNotUnknownFallback(self):
        catalog=self.Catalog("Filter: TypeAlias = Union[float,object]\n")
        rule=catalog.rules[catalog.Resolve("openai.types.example","Filter")]
        union=catalog.rules[rule["child"]]
        self.assertEqual([catalog.rules[idx]["kind"] for idx in union["choices"]],["number","any"])

    def TestFieldRenamingAppliesOnlyToFieldLevelNotNestedMetadata(self):
        tree=ast.parse("class Model(TypedDict,total=False):\n values: List[Annotated[str, PropertyInfo(alias='nested')]]\n")
        field=tree.body[0].body[0]
        name, required, _ = module.FieldFacts(field,True,False)
        self.assertEqual((name,required),("values",False))


if __name__=="__main__":
    unittest.defaultTestLoader.testMethodPrefix="Test"
    unittest.main()
