"""Use exact degrees as a gate for extrapolation over the declared complete model."""
import json
from pathlib import Path
from math import comb
from trial import outcome,real
from degree import analyze


def recover(n,blocks,r,d):
    query={x: int(outcome(blocks,r,x)=='P') for x in range(1<<n) if x.bit_count()<=d}
    predicted=[sum(value*(-1)**(d-x.bit_count())*comb(n-2-x.bit_count(),d-x.bit_count())
                   for x,value in query.items() if not x>>i&1) for i in range(n)]
    actual=[int(outcome(blocks,r,((1<<n)-1)^(1<<i))=='P') for i in range(n)]
    return len(query),predicted,actual


rows=[json.loads(s) for s in Path(__file__).with_name('first.jsonl').read_text().splitlines()]
for row in rows:
    if row['name']!='source' or row['r'] not in (231,408,482):
        continue
    r=row['r']
    def label(data):
        return ''.join('P' if (b'fn lookup' in w if r==231 else w==b'}\n') else 'F'
                       for w in data.splitlines(True))
    blocks=[(i,label(a),label(b)) for i,(a,b) in enumerate(real())]
    d=row['degrees']['P']
    q,est,truth=recover(12,blocks,r,d)
    print(r,d,q,est)
    assert est==truth
blocks=[(i,'','P') for i in range(3)]+[(0,'P','P')]
cert,_=analyze(blocks,6,4)
assert cert['P']['degree']==3
q,est,truth=recover(6,blocks,4,2)
assert q==22 and est==[0]*6 and truth==[0,0,0,1,1,1]
print('false premise',q,est,truth)
# Four categorical singleton fibers have identical histograms but different
# degrees after encoding the outcomes as integers.
for f in ((0,1,2,3),(0,1,3,2)):
    print('quadratic coefficient',f[0]-f[1]-f[2]+f[3])
