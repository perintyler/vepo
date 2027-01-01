from context366 import data,Work,Counter
from anchor358 import replay,eliminate
from source_ordinal import quotient,partition,DIRECTORY
from ordinal_diagram import compile_index
from detour import EARLY,LATE,valid
from itertools import product
import json
def prior():
    V,C,rep,R,L=data()
    old=set()
    for c in C:
        t={EARLY if x==LATE else -EARLY if x==-LATE else x for x in c}
        if not any(-x in t for x in t):old.add(tuple(sorted(t)))
    assert len(old)==2826
    return quotient(set(range(1,LATE)),sorted(old),Work())
def classify():
    V,C,rep,R,L=data()
    w=Work()
    U,Q,P=eliminate(L,R,1,(1,-1),w)
    assert replay(L,R,1,P,w)==(U,Q)
    assert not Q and all(len(L[i])==2 for i in U)
    print('immobile',sorted(U),len(P),w,flush=True)
    return sorted(U)
def masses(order,R,queries,w):
    assert queries<=set(order)and len(queries)<=16
    split=len(order)-len(queries)
    order=[v for v in order if v not in queries]+[v for v in order if v in queries]
    N,A,f=compile_index(set(order),R,order,w)
    def value(edge,S):
        x,i=edge
        while i:
            w.charge("hops",1)
            j,a,b=f.nodes[i]
            assert split<=j<len(order)
            d,i=b if order[j]in S else a
            x*=d
        return x
    def visit(j,S,n):
        if j<split:
            yield S,n;return
        v,z=A[j]
        assert v==order[j]
        a=value(z,S);b=value(z,S|{v})
        assert min(a,b)>=0 and a+b>0
        k,r=divmod(n*a,a+b)
        assert not r
        if k:yield from visit(j-1,S,k)
        if k<n:yield from visit(j-1,S|{v},n-k)
    return dict(visit(len(A)-1,frozenset(),N))if N else {}
def measure(queries):
    rep,R=prior()
    Q={rep[i]for i in queries}
    assert len(Q)==len(queries)
    counts=Counter();cost=Counter();complete=True
    sizes=json.loads(DIRECTORY.read_bytes())
    for j,(row,fixed,clauses,order)in enumerate(partition(set(rep.values()),R,Work())):
        w=Work()
        try:mass=masses(order,clauses,Q&set(order),w)
        except OverflowError as e:
            print('unknown',j,str(e),w['step'],w['apply'],flush=True)
            complete=False;continue
        assert sum(mass.values())==sizes[j]
        assert Q<=set(order)|set(map(abs,fixed))
        for state,n in mass.items():
            code=sum(1<<k for k,v in enumerate(queries)if rep[v]in state|fixed)
            counts[code]+=n
        print('leaf',j,len(mass),sizes[j].bit_length(),w['apply'],w['peak'],w['hops'],flush=True)
        cost.update({k:w[k]for k in ['apply','hops','nodes','remove']})
    print('work',cost)
    if not complete:return
    N=sum(counts.values()); assert N==sum(sizes)
    h=sum(m*m for m in counts.values())
    print('distribution',len(counts),sorted((k,round(m/N,10))for k,m in counts.items()))
    print('fraction',(N*N-h)/(N*N))
    print("counts",json.dumps(counts,sort_keys=True))
    print('histogram',N,h-N,N*N-h)
if __name__=='__main__':measure(classify())
