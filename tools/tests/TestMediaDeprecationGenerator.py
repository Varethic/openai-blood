"""Small source-generator contract checks; no provider, filesystem mutation or Python SDK execution."""
from __future__ import annotations

import ast
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from GenerateMediaBehaviorTests import DeprecationFor, SplitInvalidPlan
from GenerateMediaDeprecations import Variant, Render


class MediaDeprecationGeneratorTests(unittest.TestCase):
    def Parse(self, text):
        node=ast.parse(text).body[0]
        call=next(n for n in ast.walk(node) if isinstance(n,ast.Call) and ast.unparse(n.func).startswith(("client.","async_client.")))
        return node,call

    def test_ExactWarningAndAsyncRawCall(self):
        node,call=self.Parse("async def test_fixture(async_client):\n with pytest.warns(DeprecationWarning):\n  await async_client.videos.with_raw_response.list(limit=0)\n")
        self.assertEqual(DeprecationFor(node,call,{"client.videos.list":"deprecated"}),("client.videos.list","deprecated"))

    def test_MissingWarningOrDecoratorIsRejected(self):
        node,call=self.Parse("def test_fixture(client):\n client.files.retrieve_content('file')\n")
        with self.assertRaises(ValueError):
            DeprecationFor(node,call,{"client.files.retrieve_content":"deprecated"})
        node,call=self.Parse("def test_fixture(client):\n with pytest.warns(DeprecationWarning):\n  client.files.content('file')\n")
        with self.assertRaises(ValueError):
            DeprecationFor(node,call,{})

    def test_WrongCategoryOrMatchIsNotSilentlyAccepted(self):
        for warning in ["pytest.warns(UserWarning)","pytest.warns(DeprecationWarning,match='specific')"]:
            node,call=self.Parse("def test_fixture(client):\n with "+warning+":\n  client.videos.list()\n")
            with self.assertRaises(ValueError):
                DeprecationFor(node,call,{"client.videos.list":"deprecated"})

    def test_PathArgumentPredecodeAndFileOwnership(self):
        setup,expr=SplitInvalidPlan('PrepareRemixVideo("",std.json.decode<VideoRemixRequest>(r#"{"prompt":"x"}"#)?)?')
        self.assertEqual(setup,['let pathArg0=std.json.decode<VideoRemixRequest>(r#"{"prompt":"x"}"#)?'])
        self.assertEqual(expr,'PrepareRemixVideo("",pathArg0)')
        self.assertEqual(SplitInvalidPlan('PrepareCreateUploadPart("",ParitySample()?)?'),(['let pathArg0=ParitySample()?'],'PrepareCreateUploadPart("",move pathArg0)'))

    def test_StableEnumNamesAndPureNoticeRender(self):
        self.assertEqual(Variant("client.audio.translations.create"),"AudioTranslationCreate")
        self.assertEqual(Variant("client.videos.create_and_poll"),"VideoCreateAndPoll")
        text=Render({"client.files.retrieve_content":"use content"})
        self.assertIn('FileRetrieveContent',text)
        self.assertIn('message:"use content"',text)
        self.assertIn('pub fn MediaRouteDeprecation',text)
        self.assertNotIn("print(",text)


if __name__=="__main__":
    unittest.main()
