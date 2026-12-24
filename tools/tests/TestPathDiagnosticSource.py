"""Mutation checks for exact path guard source extraction."""
import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Advanced"))
from PathDiagnosticSource import EmptyPathField, GuardOrder, MissingMessage

class PathDiagnosticSourceTests(unittest.TestCase):
    def Source(self, sync=("first_id","second_id"), asynchronous=("first_id","second_id"), change=""):
        def guards(order):
            return "".join(f'        if not {field}:\n            raise ValueError(f"Expected a non-empty value for `{field}` but received {{{field}!r}}")\n' for field in order)
        value=("class R(SyncAPIResource):\n    def retrieve(self,first_id,second_id):\n"+guards(sync)+
               "class AR(AsyncAPIResource):\n    async def retrieve(self,first_id,second_id):\n"+guards(asynchronous))
        return value.replace("Expected a non-empty value",change) if change else value

    def TestGuardOrder(self):
        self.assertEqual(GuardOrder(self.Source(),"retrieve",("second_id","first_id")),("first_id","second_id"))

    def TestBothModesMustMatch(self):
        with self.assertRaises(AssertionError):
            GuardOrder(self.Source(asynchronous=("second_id","first_id")),"retrieve",("first_id","second_id"))

    def TestExactSourceMessage(self):
        with self.assertRaises(AssertionError):
            GuardOrder(self.Source(change="Missing"),"retrieve",("first_id","second_id"))

    def TestMissingGuard(self):
        with self.assertRaises(AssertionError):
            GuardOrder(self.Source(asynchronous=("first_id",)),"retrieve",("first_id","second_id"))

    def TestExpectedExceptionMatchesActualCall(self):
        node=ast.parse("def test_case():\n    with pytest.raises(ValueError, match="+repr(MissingMessage("item_id"))+"):\n        client.items.retrieve(item_id='')\n").body[0]
        call=next(n for n in ast.walk(node) if isinstance(n,ast.Call) and ast.unparse(n.func)=="client.items.retrieve")
        self.assertEqual(EmptyPathField(node,call),"item_id")
        call.keywords[0].value=ast.Constant("nonempty")
        with self.assertRaises(AssertionError):EmptyPathField(node,call)

if __name__=="__main__":
    # Preserve repository PascalCase test function names while explicitly
    # selecting the five genuine unittest cases.
    suite=unittest.TestSuite(PathDiagnosticSourceTests(name) for name in ("TestGuardOrder","TestBothModesMustMatch","TestExactSourceMessage","TestMissingGuard","TestExpectedExceptionMatchesActualCall"))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
