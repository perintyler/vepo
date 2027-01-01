from functools import cache
from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent/'minimax59'
sys.path.append(str(base))
from contingent import *
B,rows=json.loads((base/'game.json').read_bytes())
special=[r for r in rows if r[1]==1 and 2<=sum(c==1 for c,k in r[2])<=5 and 'warm_target' not in r[0]]
def early(limits,fn,Q):
    first=[[p,n,ops[:cap]] for (p,n,ops),cap in zip(special,limits)]
    assert all(c in (1,2) for p,n,ops in first for c,k in ops)
    rest=sorted((r for r in rows if r not in special),key=fn)
    suffix,policy,slab,stride,work=contingent(rest,Q,20,2)
    table={}
    visits=0
    @cache
    def terminal(P):
        bycost={0:(1,())}
        for count in P:
            nxt={}
            for e,(v,choose) in bycost.items():
                for cap,r in enumerate((0,count[0],sum(count))):
                    a=v*(1+r)
                    if e+cap not in nxt or nxt[e+cap][0]<a:
                        nxt[e+cap]=(a,choose+(cap,))
            bycost=nxt
        return bycost
    @cache
    def solve(T,P):
        nonlocal visits
        q=Q-sum(T)
        f=2-sum(T)+sum(map(sum,P))
        end=terminal(P)
        visits+=len(end)
        best,stop=max((v*suffix[f*slab+(20-e)*stride+q],choice) for e,(v,choice) in end.items())
        for i,(p,n,ops) in enumerate(first):
            if T[i]>=len(ops): continue
            c=ops[T[i]][0]
            t=T[:i]+(T[i]+1,)+T[i+1:]
            h=P[i]
            a=P[:i]+((h[0]+(c==1),h[1]+(c==2)),)+P[i+1:]
            value=solve(t,a)
            if f and value>best: value=min(value,solve(t,P))
            if value>best:
                best,stop=value,i
        table[T,P]=stop
        assert len(table)<=100000 and visits<=8000000
        return best
    v=solve((0,)*4,((0,0),)*4)
    print(limits,Q,v,len(table),visits,work,terminal.cache_info().currsize,flush=True)
    solve.cache_clear()
    terminal.cache_clear()
    return v,table,first,rest,policy,slab,stride
if __name__=='__main__':
    for limits,Q in [((3,5,2,3),87),((8,5,2,8),87),((8,8,3,8),87),((8,8,3,8),88)]:
        early(limits,orders()[0],Q)
