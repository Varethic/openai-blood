#!/usr/bin/env python3
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Advanced'))
from DeprecationSource import RuntimeNotice,NoticeAssertions

def Source(sync,async_):
    return f"class S(SyncAPIResource):\n{sync}    def call(self): pass\nclass A(AsyncAPIResource):\n{async_}    async def call(self): pass\n"

class DeprecationSourceTest(unittest.TestCase):
    def test_exact_runtime_lanes(self):
        self.assertEqual(RuntimeNotice(Source('    @deprecated(\"same\")\n','    @deprecated(\"same\")\n'),'call'),'same')
    def test_non_runtime_category_none(self):
        self.assertIsNone(RuntimeNotice(Source('    @deprecated(\"static\",category=None)\n','    @deprecated(\"static\",category=None)\n'),'call'))
    def test_conflicting_lanes_refused(self):
        with self.assertRaises(AssertionError):RuntimeNotice(Source('    @deprecated(\"a\")\n','    @deprecated(\"b\")\n'),'call')
    def test_duplicate_equal_runtime_decorators_are_one_operation(self):
        dec='    @deprecated(\"same\")\n    @deprecated(\"same\")\n'
        self.assertEqual(RuntimeNotice(Source(dec,dec),'call'),'same')
    def test_overload_is_not_runtime(self):
        old='    @overload\n    @deprecated(\"old\",category=None)\n    def call(self): ...\n'
        self.assertIsNone(RuntimeNotice(Source(old,old),'call'))
    def test_lookup_and_plan_assertions_generated(self):
        lines=NoticeAssertions({'operation':'client.x','message':'exact'},'call')
        self.assertEqual(len(lines),2)
        self.assertIn('AdvancedRouteDeprecation("client.x")',lines[0]);self.assertIn('call.DeprecationNotice()',lines[1]);self.assertIn('message:"exact"',lines[1])
        self.assertEqual(NoticeAssertions(None),[])

if __name__=='__main__':unittest.main()
