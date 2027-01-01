import json, sys, ast
from pathlib import Path
E=Path(sys.argv[1])
def read(f):return json.loads((E/f).read_text())
from source_score import custom_weights
q=read('native.log')
r=read('custom.log')
doc=read('weights.json')
m=q['occurrences']
assert custom_weights(doc,q['mapping'],m)==doc['weights']
assert custom_weights(doc,'bad',m) is None
for w in [[True],[0.],[],[1,2]]:
    assert custom_weights(dict(doc,weights=w),q['mapping'],1) is None
ref=ast.literal_eval(next(l for l in (E/'../rounded785/double.log').read_text().splitlines() if l.startswith('curve ')).split(' ',2)[-1])[0]
assert (q['actual'][1],q['disagreement'])==ref
assert q['score']==1000000*q['disagreement']+300*q['population']*ref[0]
ex=json.loads((E/'sweep.log').read_text().splitlines()[0])
assert r['score']==sum(doc['weights'][j] for j in r['xor'])==ex['signed']
assert r['ties']==ex['ties'] and q['ties']==ex['ties300']
assert r['actual']==ex['bill']
for x in (q,r):
    assert x['audit']['status']=='verified' and x['status']=='optimal'
    print(x['actual'],x['ties'],x['distance'],len(x['xor']),x['disagreement']/x['population'])
print('matched')
