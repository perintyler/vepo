from collections import Counter
from pathlib import Path
from functools import cache
import json
C=Counter()
def union(U):
    v=0
    for i in U:v|=i
    return v
def perm(m,a,b):
    return ((m&1)<<a)|((m&2)>>a)|((m&4)<<b)|((m&8)>>b)
P=[[perm(m,a,b) for m in range(16)] for a in range(2) for b in range(2)]
@cache
def program(mode):
    return json.loads(Path(__file__).with_name('priced-'+mode+'-adaptive.json').read_bytes())
def control(mode,send,log):
    data=program(mode)
    def relay(side,q):
        return send(int(side==12),q)
    simulate((0,)*6,relay,data)
    log['table']+=6
def idx(s):
    return [i for i in range(6) if s>>i&1]
rows=(5,5,6,9,10,10)
def state(u,a,m):
    required=union(rows[i] for i in idx(a))&~m
    def entry(r):
        edges=sorted((r[rows[i]&~m],i) for i in idx(u))
        return ((r[required],tuple(x for x,i in edges)),[i for x,i in edges],r)
    return min(map(entry,P))
def simulate(w,send,table):
    a=[0,0];u=[63,63];m=[0,0]
    tape=[]
    while w:
        C['replay']+=1
        assert C['replay']<=500000
        H=[state(u[i],a[i],m[i]) for i in range(2)]
        order=sorted(range(2),key=lambda i:H[i][0])
        key=(*[H[i][0] for i in order],w)
        j,*acts=table[str(key)]
        assert not w[0] or j==w[0]
        q=[]
        for i,(f,b) in zip(order,acts,strict=True):
            h,T,r=H[i]
            assert f<1<<len(T) and not b&~(h[0]&j)
            for k in idx(f):
                assert u[i]>>T[k]&1
                u[i]^=1<<T[k]
                q.append(6*i+T[k])
            for x in [1,2,4,8]:
                if r[b]&x:
                    assert j&x and not m[i]&x
                    q.append(6*i+next(k for k in idx(a[i]) if rows[k]&x))
        assert len(set(q))==len(q)
        if q:
            live=send(j,q)
            for i in live:
                g,k=divmod(i,6)
                a[g]|=1<<k
                m[g]|=j&rows[k]
            tape.append((j,q))
        w=w[1:]
    assert u==[0,0]
    for i in range(2):assert m[i]==union(rows[k] for k in idx(a[i]))
    return sum(len(q) for j,q in tape)-12,len(tape)

