import sys,subprocess,hashlib
from pathlib import Path
from collections import defaultdict
root=Path(sys.argv[1])
raw=subprocess.check_output([root/'probe','columns'])
head,*lines=raw.splitlines()
n,m,cap=map(int,head.split())
print('columns',n,m,cap,hashlib.sha256(raw).hexdigest())
assert m==len(lines)==95 and n==1425 and cap==1
groups=defaultdict(list)
cols={}
for i,line in enumerate(lines):
    j,meta,*col=map(int,line.split())
    assert i==j and len(col)==n
    cols[j]=col
    groups[meta,tuple(col)].append(j)
print([g for g in groups.values() if len(g)>1])
print('diff',[(i,sum(x!=y for x,y in zip(cols[i],cols[86]))) for i in (1,85,86,87,88,89,90)])

from collections import Counter
eff=subprocess.check_output([root/'probe','effects'])
print('action digest',hashlib.sha256(eff).hexdigest())
action=defaultdict(list)
for line in eff.splitlines():
    j,i,b,k,*A=line.split()
    assert len(A)==int(k) and int(i)==len(action[int(j)])
    action[int(j)].append((int(b),tuple(A)))
assert all(len(action[j])==n for j in range(m))
for t in [87,88,89,90]:
    print(t,Counter((u==v,i,j) for (i,u),(j,v) in zip(action[86],action[t])))
meta={int(r.split()[0]):r.split()[1] for r in lines}
rel=defaultdict(list)
for j in range(m):
    rel[meta[j],tuple(v for _,v in action[j])].append(j)
print('shape',[g for g in rel.values() if len(g)>1])

