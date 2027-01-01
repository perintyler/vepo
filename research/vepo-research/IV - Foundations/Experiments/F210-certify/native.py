from pathlib import Path
import json
from certify import certify
from visibility import syntax
from reads import Source
from witness import Probe
here=Path(__file__).resolve().parent
head="83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8"
receipt,=json.loads((here/'syntax.json').read_text())['results']
assert receipt['status']=='clean' and receipt['delta_id']==head and len(receipt['files'])==90
paths=sorted(f['path'] for f in receipt['files'])[:81]
calls=[]
def observe(delta,names):
    assert delta==head and len(calls)<50
    calls.append(len(names))
    return syntax(delta,names)
answers=observe(head,tuple(paths[:64]))|observe(head,tuple(paths[64:]))
assert not any(answers.values())
p=(2,6,0,8,5,1,3,7,4)
for label,hits in [('mixed',set(enumerate(p))),('blank',set()),('extra',{(i,i) for i in range(9)}|{(0,8)})]:
    panel=tuple(tuple(Probe(Source(head,paths[i*9+j]),(i,j) in hits) for j in range(9)) for i in range(9))
    for caps in ({},{'total_cap':True},{'row_caps':(2,3),'column_caps':(0,1,5)}):
        k=len(calls)
        result=certify(panel,inspect=observe,**caps)
        assert result.sources==sum(calls[k:])<=result.limit
        expected=p if label=='mixed' else tuple(range(9)) if label=='extra' and 'total_cap' in caps else None
        assert result.columns==expected
        print(label,caps,result.columns,result.sources,result.limit,len(result.batches),calls[k:],flush=True)
print('calls',len(calls))
