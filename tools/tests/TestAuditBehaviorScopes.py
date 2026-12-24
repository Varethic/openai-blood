#!/usr/bin/env python3
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from AuditBehaviorScopes import SourceScope, ScopedCounts


class ScopeTests(unittest.TestCase):
    def test_explicit_examples_import_even_with_sdk_import(self):
        self.assertEqual(SourceScope("tests/lib/mixed.py", b"from openai import OpenAI\nfrom examples.sample import run\n")[0],"example-app")
        self.assertEqual(SourceScope("tests/test_app.py", b"def test_call():\n import examples.sample\n")[0],"example-app")

    def test_alias_and_lookalike(self):
        self.assertEqual(SourceScope("tests/test_app.py",b"import examples.sample as foo\n")[0],"example-app")
        self.assertEqual(SourceScope("tests/lib/test_foo.py",b"import examples_other\n")[0],"sdk-library-candidates")
        self.assertEqual(SourceScope("tests/test_foo.py",b"from .examples import sample\n")[0],"sdk-cross-cutting-candidates")

    def test_known_separate_workflow_and_example_programs(self):
        self.assertEqual(SourceScope("tests/test_uv_workflows.py",b"from openai import OpenAI\n")[0],"python-repository-workflow")
        self.assertEqual(SourceScope("tests/test_example_programs.py",b"import runpy\n")[0],"example-app")

    def test_sdk_candidate_categories(self):
        self.assertEqual(SourceScope("tests/api_resources/test_a.py",b"from openai import OpenAI\n")[0],"sdk-resource-generated")
        self.assertEqual(SourceScope("tests/lib/test_a.py",b"from openai import OpenAI\n")[0],"sdk-library-candidates")
        self.assertEqual(SourceScope("tests/test_a.py",b"from openai import OpenAI\n")[0],"sdk-cross-cutting-candidates")

    def test_no_credit_for_partial_or_unknown(self):
        review={"a":{"status":"verified-equivalent"},"b":{"status":"verified-alternate"},"c":{"status":"partial"},
                "d":{"status":"unverified"},"e":{"status":"missing"},"f":{"status":"not-applicable"}}
        c=ScopedCounts(list("abcdefg"),review)
        self.assertEqual(c["applicableOrUnknown"],6)
        self.assertEqual(c["wholeDefinitionFloorIncludingAlternatePercent"],33.333333)
        self.assertEqual(c["strictWholeDefinitionFloorPercent"],16.666667)
        self.assertEqual(c["optimisticNonMissingCeilingPercent"],83.333333)

    def test_no_denominator(self):
        self.assertIsNone(ScopedCounts(["a"],{"a":{"status":"not-applicable"}})["wholeDefinitionFloorIncludingAlternatePercent"])


if __name__=="__main__":
    unittest.main()
