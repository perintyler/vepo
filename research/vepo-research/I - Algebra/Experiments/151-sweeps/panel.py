from itertools import combinations
from collections import Counter
from verify_prices import history
from checkpoints import line
from evidence import partition,join,full
from parity import parts
from sweeps import Sweep
from consortium import check
jobs,edges,p=history()
frames=[[p for p,_,_ in job] for job in jobs]
n=len(frames)
windows=line(frames,[1]*n).kernels
t=next(i for i in range(n) if sum(a<=i<=b for a,b in windows)==2)
deadlines=[b for a,b in windows if a<=t<=b]
k=4
pairs=list(combinations(range(k),2))
pop={():1}
witness={():()}
for i in range(t+1):
    if any(a==i for a,b in windows):
        pop={x+(tuple(range(k)),):w for x,w in pop.items()}
        witness={x+(tuple(range(k)),):r for x,r in witness.items()}
    for u,v in pairs:
        q=partition(k,[(u,v)])
        new=Counter(pop)
        signs=dict(witness)
        for x,w in pop.items():
            y=tuple(join(a,q) for a in x)
            new[y]+=w
            signs.setdefault(y,witness[x]+((i,u,v),))
        pop,witness=new,signs
    if i<t and any(b==i for a,b in windows):
        pop={x[1:]:w for x,w in pop.items() if full(x[0])}
        witness={x[1:]:r for x,r in witness.items() if full(x[0])}
parts4=sorted([partition(k,((i,m.index(x)) for i,x in enumerate(m))) for m in parts(k,k)],key=lambda a:-len(set(a)))
s=Sweep(parts4,lambda a,b:join(a,b)==b,2)
def forest(i,p):
    return [(i,j,a) for j,a in enumerate(p) if j!=a]
always=[(i,0,v) for i in range(deadlines[-1]+1,n) for v in range(1,k)]
queries=[]
for q in s.flags:
    end=forest(deadlines[0],q[1])+forest(deadlines[1],q[0])+always
    total=sum(pop[x] for x,r in witness.items() if check(k,frames,list(r)+end) is None)
    queries.append(total)
target=tuple(pop.get(f,0) for f in s.flags)
assert len(pop)==60 and s.transform(queries,True)==target and s.transform(target)==tuple(queries)
print(n,t,deadlines,len(pop),len(queries),len(set(queries)),sum(target),min(target),max(target))
print('zeta incidences',sum(sum(len(t) for i,t in entries) for op,entries in s.ops if op=='zeta'),'dense',len(target)**2)
