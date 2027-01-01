from pathlib import Path
import json
from certify import certify
from witness_plan import plan
from visibility import syntax
from reads import Source
from witness import Probe
here=Path(__file__).resolve().parent
head="19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869"
receipt,=json.loads((here/'syntax.json').read_text())['results']
assert receipt['status']=='clean' and receipt['delta_id']==head and len(receipt['files'])==92
paths=sorted(f['path'] for f in receipt['files'])[:81]
calls=[]
def observe(delta,names):
    assert delta==head and len(calls)<25
    calls.append(len(names))
    return syntax(delta,names)
prices=(5,6,6,8,100)
offers=((0,1),(0,1),(0,2),(1,2),(2,3),(0,3),(1,4),None,None)
P=plan(prices,offers,budget=63)
assert P.net==P.upper>0
print(P)
flags=observe(head,tuple(paths[:64]))|observe(head,tuple(paths[64:]))
assert not any(flags.values())
p=(2,6,0,8,5,1,3,7,4)
panel=tuple(tuple(Probe(Source(head,paths[9*i+j]),p[i]==j) for j in range(9)) for i in range(9))
def established(i):
    return sum(flags[z.source.path]!=z.expected_fault for z in panel[i])<=1
# Withhold both offers from a single named provider on the last scenario.
for team in ((),P.providers,P.providers[1:]):
    caps=tuple(i for i,pair in enumerate(offers) if pair and set(pair)<=set(team))
    assert all(established(i) for i in caps)
    start=len(calls)
    C=certify(panel,row_caps=caps,inspect=observe)
    assert C.columns==p and C.sources==sum(calls[start:])<=C.limit
    if team==P.providers:assert C.limit==P.reads
    print(team,caps,C.limit,C.sources,calls[start:])
print('total calls',len(calls))
