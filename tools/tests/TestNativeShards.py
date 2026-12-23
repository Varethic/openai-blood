#!/usr/bin/env python3
"""Pure offline inventory and fail-closed report parser tests."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("NativeShards", Path(__file__).resolve().parents[1] / "TestNativeShards.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class NativeShardTests(unittest.TestCase):
    def TestInventoryAndFingerprint(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "src").mkdir(); (root / "tests").mkdir()
            for name in ("package.blood", "package.lock", "workspace.blood"):
                (root / name).write_text("fixture\n")
            (root / "src" / "A.blood").write_text('namespace sample\ntest "first" {}\n')
            test = root / "tests" / "B.blood"
            test.write_text('namespace sample\n// test "not a declaration"\ntest "escaped \\"name\\"" {}\n')
            self.assertEqual(module.Inventory(root), ['sample.escaped "name"', 'sample.first'])
            before = module.Fingerprint(root)
            test.write_text('namespace sample\ntest "second" {}\n')
            self.assertNotEqual(before, module.Fingerprint(root))

    def TestDuplicateAndUnsupportedSyntaxFail(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); (root / "src").mkdir(); (root / "tests").mkdir()
            test = root / "tests" / "Bad.blood"
            for body in ('namespace sample\ntest invalid {}\n', 'namespace sample\ntest "same" {}\ntest "same" {}\n'):
                test.write_text(body)
                with self.assertRaises(ValueError): module.Inventory(root)

    def Report(self):
        return {"ok":True,"choices":[{"name":"n.a","engine":"native","refusal":""}],"passed":1,"executed":1,"cached":0,"failed":0,"skipped":0,"refused":0,"head":"fixture-graph","compiler_hash":"fixture-compiler"}

    def TestExactNativeChoiceAndGraph(self):
        seen, graph = set(), {}
        self.assertEqual(module.ValidateShard(self.Report(), ["n.a"], seen, graph), (1,0))
        self.assertEqual(seen, {"n.a"})
        with self.assertRaises(ValueError): module.ValidateShard(self.Report(), ["n.a"], seen, graph)
        wrong = self.Report(); wrong["head"] = "different"
        with self.assertRaises(ValueError): module.ValidateShard(wrong, ["n.a"], set(), graph)

    def TestRefusedSkippedMissingVmAndWrongNameFail(self):
        for mutate in (lambda x:x.update(refused=1),lambda x:x.update(skipped=1),lambda x:x.update(passed=0),lambda x:x["choices"][0].update(engine="vm"),lambda x:x["choices"][0].update(name="unexpected"),lambda x:x.update(executed=0),lambda x:x["choices"].append(x["choices"][0])):
            report=self.Report(); mutate(report)
            with self.assertRaises(ValueError): module.ValidateShard(report,["n.a"],set(),{})

if __name__ == "__main__":
    loader = unittest.TestLoader(); loader.testMethodPrefix = "Test"
    result = unittest.TextTestRunner(verbosity=2).run(loader.loadTestsFromTestCase(NativeShardTests))
    raise SystemExit(0 if result.wasSuccessful() and result.testsRun == 4 else 1)
