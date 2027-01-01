from tour import tour
from itertools import combinations_with_replacement
from pathlib import Path
import json
count=0
def check(s):
    global count
    group=[j for j,c in enumerate(s) for _ in range(c)]
    p=len(s)
    n=len(group)
    d=next(i for i in range(1,p+1) if sum(s[:p-i])<=i)
    maxcalls=0
    for mask in range(1<<n):
        count+=1
        log=[]
        live={i for i in range(n) if mask>>i&1}
        def visit(j,v):
            assert len(set(v))==len(v)>0
            log.append((j,v))
            return set(v)&live
        tour(group,list(range(p)),visit)
        got=[(j,i if group[i]==j else -1) for j,v in log for i in v if i in live]
        need={(j,i if group[i]==j else -1) for j in range(p) for i in live}
        assert set(got)==need and len(got)==len(need)
        assert sorted(i for j,v in log for i in v if i not in live)==sorted(set(range(n))-live)
        maxcalls=max(maxcalls,len(log))
    assert maxcalls==p+d-1,(s,d,maxcalls)
for p in range(2,7):
    for s in combinations_with_replacement(range(1,6),p):
        if sum(s)<=10:check(s)
check((2,)*6)
print('cases',count)
assert count<=300000
def audit(i):
    rows=json.loads((Path(__file__).parent/f'payload{i}.json').read_text())['trace']
    recorded=[]
    for r in rows:
        t=r['result']['tour']
        assert t['reports']==[e['report'] for e in r['observed']]
        recorded.append((r['active'],r['missing'],[(v['idx'],v['path']) for v in t['tape']]))
    return recorded
assert audit(2)==audit(3)
