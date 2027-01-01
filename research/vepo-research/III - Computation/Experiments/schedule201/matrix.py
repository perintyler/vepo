import sys,hashlib,gzip,json
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent.parent/'automatic198'/'payload1.json.gz'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='a95997bc26b9703f3ce0ec7b745d09256975ea4fb75ecad83a8c1ba58d667edf'
with gzip.open(p) as f:d=json.load(f)
sys.argv=['adaptive','','','','',sys.argv[1]]
from adaptive import Monitor
docs=[s.encode() for s in d['entries'][:64]]
issues=[x['files'][0]['issue'] for x in d['history'][0]['observes'][1]['report']['results'][:64]]
C=Counter()
rows=[]
for i,data in enumerate(docs):
    m=Monitor('remember',docs)
    q,j=m.project(i,data)
    assert j=='refuse' or (j==i and q==issues[i])
    covered=[]
    for k,_ in enumerate(docs):
        _,w,idx=m.s[k]
        hit,key=idx.find(w)
        if hit:
            assert idx.leaves[-hit]==(issues[k],i)
            covered.append(k)
    assert (j=='refuse')==(not covered)
    C.update(m.cost)
    rows.append(covered)
    print(i,j,covered)
print('cost',C)
for i,A in enumerate(rows):
    if A:assert i in A and all(rows[j]==A for j in A)
for s in d['history']:
    eligible={i for i,x in enumerate(s['observes'][0]['report']['results'][:64]) if x['status']!='unavailable'}
    for i in eligible:
        for j in eligible.intersection(rows[i]):
            q=s['observes'][1]['report']['results'][j]
            assert q['files'][0]['issue']==issues[i] and q['files'][0]['digest']==d['dgs'][j]
print('matrix',json.dumps(rows))
