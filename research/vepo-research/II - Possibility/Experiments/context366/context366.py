from hashlib import sha256
from pathlib import Path
import json
from collections import Counter
from detour import valid,PLAN
from mask366 import *
def data():
    raw=(Path(__file__).parent/'instance.log').read_bytes()
    assert sha256(raw).hexdigest()=='1fb85c6cccddeb679f738b8699b9848205395918f6405b09c14f6d8e2739a0af'
    V,C,D,R=json.loads(raw)
    rep={int(i):j for i,j in D.items()}
    L=defaultdict(set)
    for i,v in rep.items():L[v].add(V[i-1])
    return V,tuple(map(tuple,C)),rep,tuple(map(tuple,R)),dict(L)
if __name__=='__main__':
    from isolate339 import Solver,xlit,either
    V,C,rep,R,L=data()
    H=[x for r in PLAN for x in r]
    assert all(Counter(rep.values())[abs(x)]==1 for x in H)
    w=Work();keep=exclude(R,H,w)
    print('settings',len(keep),Counter(m.bit_count()for m in keep),w)
    t=max(m.bit_count()for m in keep)
    high=[m for m in keep if m.bit_count()==t]
    with Solver()as s:
        rows=[f'(declare-const x{i} Bool)'for i in sorted(L)]
        rows += ['(assert '+either(xlit(x,set(),0)for x in c)+')'for c in R]
        rows.append(f'(assert ((_ at-least {t}) '+' '.join(xlit(-x,set(),0)for x in H)+'))')
        s.add('\n'.join(rows));status=s.check()
        print(status,t,s.used)
        if status=='sat':
            A,_=s.values(L,set())
            X={i for i in rep if rep[i]in A}
            m=sum(1<<j for j,x in enumerate(H)if (abs(x)in X)!=(x>0))
            assert m in high and valid(X,C)
            print('attain',sorted(abs(x)for j,x in enumerate(H)if m>>j&1),hex(sum(1<<v for v in X)))
    for x in H:
        print('harms',x,[c for c in R if -x in c][:10])
