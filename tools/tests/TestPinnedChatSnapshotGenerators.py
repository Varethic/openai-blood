# Offline checks for restricted source snapshot interpretation and deterministic rendering.
import ast
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from GeneratePinnedChatCompletionSnapshots import ReprValue,UnformatRepr,RecordedRepr,Literal
from GeneratePinnedChatStreamingSnapshots import Compute

class TestPinnedChatSnapshotGenerators(unittest.TestCase):
    def testReprDoesNotExecute(self):
        self.assertEqual(ReprValue(ast.parse("Model(value='ok', flag=True, n=-0.5)",mode='eval').body),{'value':'ok','flag':True,'n':-0.5})
        with self.assertRaises((AssertionError,ValueError)):
            ReprValue(ast.parse("__import__('os').system('never')",mode='eval').body)
        with self.assertRaises((AssertionError,ValueError)):
            ReprValue(ast.parse("(lambda: 1)()",mode='eval').body)

    def testRichWrapAndEnumAreLiteralData(self):
        raw="Model(color=<Color.RED: 'red'>, label=\"<Color.RED: 'red'>\", text='a\nb\\n')"
        actual=ReprValue(ast.parse(UnformatRepr(raw),mode='eval').body)
        self.assertEqual(actual,{'color':'red','label':"<Color.RED: 'red'>",'text':'ab\n'})

    def testRecordedParsedValuesSeparateFromWire(self):
        source='''def test_recorded():
            assert print_obj(result.choices, monkeypatch) == snapshot("[ParsedChoice(index=0,message=ParsedChatCompletionMessage(parsed=Location(city='SF'),tool_calls=None,refusal=None))]")
        '''
        node=ast.parse(source).body[0]
        projections,events,selectors=RecordedRepr(node)
        self.assertEqual(projections,[{'index':0,'parsed':{'city':'SF'},'tools':[],'absentMessageFields':['refusal','tool_calls']}])
        self.assertEqual(events,[])
        self.assertEqual(selectors[0]['selector'],'result.choices')

    def testCatalogExactResponseAndProjection(self):
        root=Path(__file__).resolve().parents[2]
        rows=json.loads((root/'docs/PinnedChatCompletionSnapshotInventory.json').read_text())['rows']
        self.assertEqual(len(rows),11)
        native=(root/'tests/PinnedChatCompletionSnapshots.blood').read_text()
        for row in rows:
            self.assertIn(f'test "{row["label"]}"',native)
            self.assertIn(Literal(row['response']),native)
        # Full byte reconstruction uses the source archive, because the indexed
        # JSON inventory intentionally sorts object keys for stable review.
        strict=next(r for r in rows if r['upstream'].endswith('::test_parse_strict_tools'))
        self.assertEqual(strict['strictNames'],['get_weather'])
        self.assertEqual(strict['parsedProjections'][0]['tools'][0]['parsed'],{'city':'San Francisco','state':'CA'})

    def testIndependentEventAccumulator(self):
        common={'id':'test','created':1,'object':'chat.completion.chunk','model':'m'}
        rows=[{**common,'choices':[{'index':0,'delta':{'content':'a'},'finish_reason':None,'logprobs':None}]},
              {**common,'choices':[{'index':0,'delta':{'content':'b'},'finish_reason':'stop','logprobs':None}]}]
        wire=''.join('data: '+json.dumps(row)+'\n\n' for row in rows)+'data: [DONE]\n\n'
        chunks,final,events=Compute(wire,set(),False)
        self.assertEqual(chunks,rows)
        self.assertEqual(final['choices'][0]['message']['content'],'ab')
        self.assertEqual([event['kind'] for event in events],['chunk','content.delta','chunk','content.delta','content.done'])
        self.assertEqual(events[-1]['text'],'ab')

if __name__=='__main__':unittest.main()
