from fractions import Fraction as F
from pathlib import Path
import json
S={'x':3,'y':12,'b':15}
R=(5,5,6,9,10,10)
head={'x':108,'y':109,'b':119}
def bits(a):return [i for i in range(6) if a>>i&1]
def union(v):
    n=0
    for x in v:n|=x
    return n
def audit(menu,goal):
    obj=json.loads(Path(__file__).with_name(menu+'.json').read_bytes())
    w=obj['word']
    rows=0
    used=[0]*len(w)
    seen=set()
    for a in range(64):
        u,n,m=63,0,0
        live=0
        for t,j in enumerate(w):
            key=f'{t},{u},{n},{m}'
            if key not in obj['table']:continue
            seen.add(key)
            f,b=obj['table'][key]
            assert f or b
            assert not f&~u and not b&~(n&~m&S[j])
            assert j!='b' or not b
            used[t]+=1
            for i in bits(f):
                if not a>>i&1:rows+=362
                elif j=='b':rows+=(532,532,576,474,524,524)[i]
                else:rows+={1:330,2:380,4:389,8:331}[S[j]&R[i]]
            for i in bits(b):
                assert any(R[k]>>i&1 for k in bits(live))
                rows+=(330,380,389,331)[i]
            live|=a&f
            u^=f
            n=union(R[k] for k in bits(live))
            m|=b|union(R[k]&S[j] for k in bits(a&f))
        assert u==0 and n==m
    assert rows==goal and seen==set(obj['table'])
    print(menu,w,used,rows)
    return lambda M:sum(head[j]*(1-F(64-k,64)**M) for j,k in zip(w,used))
plain=audit('xy',152554)
pack=audit('xyb',147514)
for M in range(1,19):
    lower=217-109*F(1,64)**M
    saving=M*F(5040,64)
    print(M,*[round(float(v),3) for v in (plain(M),pack(M),saving+lower-pack(M),saving+plain(M)-pack(M))])
    if M>=14:assert saving+lower>pack(M)
assert 15*F(5040,64)+217-109*F(1,64)**15>1334

