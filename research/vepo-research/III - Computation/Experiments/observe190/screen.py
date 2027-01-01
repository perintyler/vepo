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

import random
r=random.Random(190)
def cases():
    for prefix in [b'var x = ',b'func f(){',b'type A ',b'']:
        for tail in [b'a[1](x)',b'x[1,2]{3}',b'x[1](2)', b'1 + )',b'1 2',b'1,1',b'1[1]',b'1:',b'1[1](1)',b'a[1,1](1)']:
            yield b'package p\n'+prefix+tail+b'\n'
    for i in range(850):
        p=r.choice([b'package p\nvar x = ',b'package p\nfunc f(){',b'package p\ntype T ',b''])
        t=r.choices([b'1234',b'1234',b'1234',b'x',b'(',b')',b'[',b']',b'{',b'}',b'.',b',',b':',b';',b'=',b'+',b'*',b'if',b'func'],k=r.randrange(4,18))
        yield p+b' '.join(t)+b'\n'
S=list(cases())
assert len(S)<900
stream=b''.join(f'{len(s)} 1\n'.encode()+s for s in S)
rows=subprocess.check_output([root/'probe'],input=stream).decode().splitlines()
M=[]
for i,(s,row) in enumerate(zip(S,rows,strict=True)):
    _,k,guard,label=row.split('\t')
    M.append(tuple(map(int,guard.split(',')))[4:])
for j in range(4):
    indices=[i for i in range(len(M)) if M[i][j]]
    print(j,len(indices),sum(x[j] for x in M))
    for i in indices[:4]:print(i,M[i],S[i])

