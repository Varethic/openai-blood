#!/usr/bin/env python3
# Standard-library tests for exact data type generation and canonical operation binding.
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
tools=root/"tools"
sys.path.insert(0,str(tools))
from GenerateExactDataModels import Load,ModelGenerator
from GenerateExactDataRoutes import Render, QueryPairs
from AuditExactDataModels import Audit

class TestExactModelGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=Load(root)
        cls.gen=ModelGenerator(cls.data)
        cls.types,cls.routes=cls.gen.Build()

    def TestAllCatalogNamesAndRoutesHaveNativeExpressions(self):
        self.assertEqual(set(self.types),set(self.data["entries"]))
        self.assertEqual(set(self.routes),{r["name"]for r in self.data["routes"]})
        self.assertEqual(len(self.types),449)
        self.assertEqual(len(self.routes),46)
        self.assertEqual(len(self.gen.defs),420)
        self.assertEqual(len({name for name,_ in self.gen.defs.values()}),420)

    def TestTrueAliasAndIdenticalResponseShapesDeduplicate(self):
        pairs=[
            ("openai.types.fine_tuning.FineTuningJobIntegration","openai.types.fine_tuning.FineTuningJobWandbIntegrationObject"),
            ("openai.types.EvalCreateResponse","openai.types.EvalRetrieveResponse"),
            ("openai.types.evals.RunCreateResponse","openai.types.evals.RunListResponse"),
            ("openai.types.fine_tuning.checkpoints.PermissionCreateResponse","openai.types.fine_tuning.checkpoints.PermissionListResponse"),
            ("openai.types.StaticFileChunkingStrategyObject","openai.types.StaticFileChunkingStrategyObjectParam"),
        ]
        for left,right in pairs:
            self.assertEqual(self.gen.entries[left],self.gen.entries[right])
            self.assertEqual(self.types[left],self.types[right])

    def TestDifferentWireContractsStayDistinct(self):
        self.assertNotEqual(self.types["openai.types.FileChunkingStrategy"],self.types["openai.types.FileChunkingStrategyParam"])
        self.assertNotEqual(self.types["openai.types.evals.RunCreateResponse"],self.types["openai.types.evals.run_create_params.RunCreateParams"])
        self.assertNotEqual(self.routes["client.fine_tuning.checkpoints.permissions.list"],
                            self.routes["client.fine_tuning.checkpoints.permissions.retrieve"])

    def TestRequiredNullableOptionalNullableAndOptionalNonNullProduceDifferentFieldTypes(self):
        key=self.gen.entries["openai.types.vector_stores.file_update_params.FileUpdateParams"]
        text=self.gen.defs[key][1]
        self.assertIn("pub attributes: DataRequiredNullable<Map<str,",text)
        self.assertIn("attributes:ExactReadRequired<DataRequiredNullable",text)
        batch=self.gen.entries["openai.types.batch_create_params.BatchCreateParams"]
        text=self.gen.defs[batch][1]
        self.assertIn("pub metadata: DataOptionalField<Map<str,str>> = .Missing",text)
        self.assertIn("pub outputExpiresAfter: Option<",text)
        self.assertIn("outputExpiresAfter:ExactReadOptional<",text)

    def TestMetadataQueryNullAndEmptyMapSerializeToNoPairs(self):
        self.assertEqual(QueryPairs({"metadata":None,"limit":5}),[("limit","5")])
        self.assertEqual(QueryPairs({"metadata":{},"limit":5}),[("limit","5")])
        self.assertEqual(QueryPairs({"metadata":{"a":"", "z":"value"},"limit":5}),[("limit","5"),("metadata[a]",""),("metadata[z]","value")])

    def TestExactRouteWrappersDoNotAcceptContradictoryDuplicatedPathIds(self):
        out=Render(root)
        bindings=json.loads(out["docs/DataExactOperationBindings.json"])["operations"]
        owned={r["operation"]:r["pathOwnedByRequest"] for r in bindings if r["pathOwnedByRequest"]}
        self.assertEqual(owned,{"client.evals.runs.output_items.list":["eval_id"],
            "client.vector_stores.files.update":["vector_store_id"],
            "client.vector_stores.file_batches.list_files":["vector_store_id"]})
        self.assertEqual(len({r["prepare"]for r in bindings}),46)
        self.assertEqual(len({r["direct"]for r in bindings}),46)

    def TestNativeBodyQueryWrappersAndModelBindingManifestAreDeterministic(self):
        out=Render(root)
        for name,source in out.items():
            self.assertEqual((root/name).read_bytes(),source.encode())
        for n,source in enumerate(self.gen.RenderModels(),1):
            self.assertEqual((root/f"src/Models/DataExact/Shapes{n}.blood").read_bytes(),source.encode())
        expected=json.loads((root/"docs/DataExactBindings.json").read_text())
        self.assertEqual(expected["bindings"],self.types)
        self.assertEqual(expected["routeResponses"],self.routes)

    def TestIndependentNativeFieldAndUnionAuditMatchesGraph(self):
        result=Audit(root)
        self.assertEqual(result["auditedGeneratedNativeDeclarations"],420)
        totals=result["totals"]
        self.assertEqual((totals["wireFields"],totals["requiredFields"],totals["optionalNonNullFields"],totals["optionalNullableFields"]),(984,473,180,331))
        self.assertEqual(totals["unionArms"],223)

    def TestAuditDetectsWrongWireKeyAndWeakenedRequiredness(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout=Path(temp)
            files=["src/Models/DataContractCatalog.blood"]+[f"src/Models/DataExact/Shapes{i}.blood" for i in range(1,len(self.gen.RenderModels())+1)]
            for relative in files:
                p=checkout/relative
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes((root/relative).read_bytes())
            target=checkout/"src/Models/DataExact/Shapes1.blood"
            base=target.read_text()
            changed=base.replace('ExactWriteField(mut out,mut at,mut first,"type",x.wireType)', 'ExactWriteField(mut out,mut at,mut first,"wrong_type",x.wireType)',1)
            self.assertNotEqual(base,changed)
            target.write_text(changed)
            with self.assertRaises(ValueError): Audit(checkout)
            changed=base.replace("pub completionWindow: str", "pub completionWindow: Option<str> = .None",1)
            self.assertNotEqual(base,changed)
            target.write_text(changed)
            with self.assertRaises(ValueError): Audit(checkout)

    def TestPublicTypeReferencesHaveExplicitStaticBindings(self):
        for name in self.data["indexedPublicRefs"]:
            expression=self.types[name]
            self.assertTrue(expression.startswith(("DataExact","Vec<","DataStaticChunk","Batch","EvalAPIError")))
            if expression.startswith("DataExact"):
                self.assertIn(expression,{n for n,_ in self.gen.defs.values()})


if __name__=="__main__":
    unittest.defaultTestLoader.testMethodPrefix="Test"
    unittest.main()
