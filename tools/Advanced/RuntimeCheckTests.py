"""Offline fixture for CheckBloodRuntime's source-to-SDK change classification."""
from CheckBloodRuntime import compare
import unittest

class Changes(unittest.TestCase):
    def test_discriminates_added_removed_changed_and_unchanged(self):
        old = {"symbols":{"stable":{"signature":"s","definitionHash":"x"},"changed":{"signature":"c","definitionHash":"1"},"abi":{"signature":"old","definitionHash":"2"},"gone":{"signature":"g","definitionHash":"3"}},"areas":{"HTTP":{"files":["x.blood"],"symbols":["stable","changed","abi","gone"]}}}
        new = {"symbols":{"stable":{"signature":"s","definitionHash":"x"},"changed":{"signature":"c","definitionHash":"9"},"abi":{"signature":"new","definitionHash":"8"},"new":{"signature":"n","definitionHash":"7"}},"areas":{"HTTP":{"files":["x.blood"],"symbols":["stable","changed","abi","new"]}}}
        diffs=compare(old,new)
        self.assertEqual({x['symbol']:x['change'] for x in diffs},{"abi":"signature changed","changed":"definition changed (signature unchanged)","gone":"removed or unresolvable","new":"newly resolved"})
        self.assertTrue(all(x['review']==['x.blood'] for x in diffs))
        self.assertEqual(compare(new,new),[])
    def test_reports_every_affected_sdk_area_and_file(self):
        before = {"symbols":{"api":{"signature":"s","definitionHash":"old"}},"areas":{"Core":{"files":["src/Core/Core.blood"],"symbols":["api"]},"Media":{"files":["src/Resources/MediaFiles.blood"],"symbols":["api"]}}}
        after = {"symbols":{"api":{"signature":"s","definitionHash":"new"}},"areas":{"Core":{"files":["src/Core/Core.blood"],"symbols":["api"]},"Media":{"files":["src/Resources/MediaFiles.blood"],"symbols":["api"]}}}
        row = compare(before,after)[0]
        self.assertEqual(row["areas"],["Core","Media"])
        self.assertEqual(row["review"],["src/Core/Core.blood","src/Resources/MediaFiles.blood"])
if __name__=="__main__":
    unittest.main()
