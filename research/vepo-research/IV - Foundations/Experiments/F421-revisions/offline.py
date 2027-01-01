import json
from pathlib import Path
from collections import Counter
from edit_index import EditIndex,ReadPlan,Unavailable
here=Path(__file__).parent
inputs=json.loads((here/'input.json').read_text())
saved=json.loads((here/'saved.json').read_text())
ids={(i,d,p):(e,h) for i,d,p,e,h in saved}
paths=[p for *_,ps in inputs for p in ps]
assert len(paths)==len(set(paths))==21 and len(ids)==60
for i,a,b,ps in inputs:
    for p in ps:
        assert ids[i,a,p]==(False,None)
        assert ids[i,b,p][0] and ids[i,b,p]==ids[i,inputs[-1][2],p]
units=0
def charge(k):
    global units
    assert units+k<=500000
    units+=k
def layout(name,slots):
    assert len(slots)==len(set(slots))==21
    def record(s):
        g,j=divmod(s,9)
        return (g,((g if g<14 else (g-14-j)%14)*9+j))
    def waves(xx):
        if not xx:return 0
        return max(max(Counter(t).values()) for t in zip(*(record(s) for s in xx)))
    # Exact under exclusive writes by bipartite edge coloring.
    charge(21)
    writes=[waves(slots[i:i+3]) for i in range(0,21,3)]
    reads=Counter()
    for i in range(7):
        index=EditIndex(28)
        def verify(j):
            active=slots[3*i:3*j]
            charge(100+len(active))
            try:
                plan=ReadPlan(index.first_batch())
                assert plan.decode(index.second_batch(plan))==tuple(sorted(active))
                return len(plan.addresses)
            except Unavailable as e:
                assert len(active)>3 and 'budget' in str(e)
                return -1
        for j in range(i,7):
            for s in slots[3*j:3*j+3]:index.transition(s,now_changed=True)
            reads[verify(j+1)]+=1
        for j in reversed(range(i,7)):
            for s in slots[3*j:3*j+3]:index.transition(s,now_changed=False)
            verify(j)
        assert index.recover()==()
    print(name,'writes',writes,'total',sum(writes),'pooled',waves(slots),'second reads',sorted(reads.items()))
layout('packed',list(range(21)))
layout('lexical',[sorted(paths).index(p) for p in paths])
layout('role',[i%3*9+i//3 for i in range(21)])
layout('spread',[i*9 for i in range(21)])
print('with replay',2*units)
