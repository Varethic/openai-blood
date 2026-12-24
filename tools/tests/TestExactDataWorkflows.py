#!/usr/bin/env python3
"""Offline tests for exact-data pager and model-extra binding generation."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'tools'))
from GenerateExactDataModels import Load, ModelGenerator
from GenerateExactDataPagers import Render as RenderPagers
from GenerateExactKnownFields import Render as RenderFields


class TestExactWorkflowGenerators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Load(root)
        cls.gen = ModelGenerator(cls.catalog)
        cls.gen.Build()
        cls.pagers = RenderPagers(root)
        cls.fields = RenderFields(root)

    def TestPagersMatchEveryPinnedCursorMethodAndConversationRule(self):
        pinned = {r['name']: r['responsePage'] for r in self.catalog['routes']
                  if r['responsePage'] in {'SyncCursorPage', 'SyncConversationCursorPage'}}
        rows = json.loads(self.pagers['docs/DataExactPagerBindings.json'])['pagers']
        self.assertEqual({r['operation'] for r in rows}, set(pinned))
        self.assertEqual(len(rows), 11)
        self.assertEqual(len({r['factory'] for r in rows}), 11)
        for row in rows:
            self.assertEqual(row['cursor'], 'last_id' if pinned[row['operation']] == 'SyncConversationCursorPage' else 'last item id')
        singles={r['name'] for r in self.catalog['routes'] if r['responsePage']=='SyncPage'}
        self.assertEqual(singles, {'client.vector_stores.search','client.vector_stores.files.content','client.fine_tuning.checkpoints.permissions.create'})

    def TestKnownFieldsMatchCanonicalNativeGraphsWithoutPretendingOpenShapesAreRecords(self):
        shapes = {name:key for key,(name,_) in self.gen.defs.items()}
        inventory=json.loads(self.fields['docs/DataExactKnownFields.json'])
        rows=inventory['knownFields']
        self.assertEqual(sum(isinstance(v,list) for v in rows.values()),243)
        self.assertEqual(sum(isinstance(v,dict) for v in rows.values()),45)
        self.assertEqual(inventory['nativeFixtureCases'],399)
        for name,body in rows.items():
            shape=shapes[name]
            if isinstance(body,list):
                self.assertEqual(shape[0],'record')
                self.assertEqual(body,[f[0] for f in shape[1]])
            else:
                self.assertEqual(shape[0],'union')
                self.assertTrue(all(arm[0]=='record' for arm in shape[1]))
                self.assertEqual(sorted(body.values()),sorted([f[0] for f in arm[1]] for arm in shape[1]))
        self.assertNotIn('DataExactVectorStoreSearchParamsFiltersAlternative2FiltersItem',rows)
        self.assertNotIn('DataExactVectorStoreSearchHitAttributesValue',rows)

    def TestGeneratedSourcesAndFixtureInventoryAreByteDeterministic(self):
        for relative,content in {**self.pagers,**self.fields}.items():
            self.assertEqual((root/relative).read_bytes(),content.encode())

    def TestEveryKnownFieldImplementationHasExactNativeFixture(self):
        source=self.fields['src/Models/DataExactKnownFields.blood']
        fixtures=self.fields['tests/DataExactKnownFieldsTests.blood']
        inventory=json.loads(self.fields['docs/DataExactKnownFields.json'])
        self.assertEqual(fixtures.count('CheckKnown(record,'),399)
        self.assertEqual(source.count('impl DataModelWireShape for '),288)
        for name,keys in inventory['knownFields'].items():
            self.assertIn(f'impl DataModelWireShape for {name} ',source)
            if isinstance(keys,list):
                self.assertIn(f'ParseDataModelRecord<openai.{name}>',fixtures)
            else:
                for variant in keys:
                    self.assertIn(f'openai.{name}.{variant}(',fixtures)


if __name__=='__main__':
    unittest.defaultTestLoader.testMethodPrefix='Test'
    unittest.main()
