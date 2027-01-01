from ext575 import *
from resource_blocks import solve as dp
from itertools import product
def price(p):
    n=p.a.total
    K=p.chunks
    T=[soft(r,g,2*v>n) for _,_,r,g,b,v in K if 2*v!=n]
    W=[b*abs(2*v-n) for *_,b,v in K if 2*v!=n]
    base=sum(b*min(v,n-v) for *_,b,v in K)
    return T,W,base
def upper(p,C,J,x,y,u,v):
    V,R,G,B,Z=subcube(p,C,J,x,y)
    w=Work()
    fixed={i if x[i] else -i for i in x if i not in V}|{TRUE}
    live=labels(p.chunks,x)
    terms=[]
    for j,(_,_,r,g,b,t) in enumerate(p.chunks):
        key=tuple(i for i in (r,g) if i not in fixed)
        if -r in fixed or -g in fixed or not key:continue
        if t*2!=p.a.total:terms.append((key,live[j],0,b*(p.a.total-2*t)*(-1 if live[j] else 1)))
    common={j for j in J if live[j]}
    assert all(not Z[j] for j in common)
    result=[]
    for Q in sorted(B,key=len,reverse=True):
        H=[j for j in J if Z[j]&Q]
        assert all(Z[j]<=Q for j in H)
        L=[term for term in terms if abs(term[0][0]) in Q]
        for k,j in enumerate(H):
            key=tuple(i for i in p.chunks[j][2:4] if i not in fixed)
            L.append((key,False,1<<k,0))
        table=dp(Q,[row for row in R if abs(row[0]) in Q],L,x,w)
        w['live']-=len(table)+1
        T={}
        for S in range(1<<len(H)):
            w.charge('supersets',len(table))
            D=frozenset(j for k,j in enumerate(H) if S>>k&1)
            z,m,h=min((d,m,h) for h,(d,n,m) in table.items() if h&S==S)
            a=x|{i:y[i] for i in Q if m>>i&1}
            w.charge('check',len(C)+len(p.chunks))
            assert all(satisfies(c,a) for c in C) and cost(p,a)==u+z
            l=labels(p.chunks,a)
            assert all(l[j] for j in D|common)
            assert h==sum(1<<k for k,j in enumerate(H) if l[j])
            T[D]=(z,m)
        assert T[frozenset()][0]==0
        print('block',H,len(table),len(set(T.values())),len(set(z for z,m in T.values())))
        result.append((frozenset(H),T))
    assert sum(t[h][0] for h,t in result)==v-u
    print('upper',dict(w))
    return result
if __name__=='__main__':upper(*endpoints())
