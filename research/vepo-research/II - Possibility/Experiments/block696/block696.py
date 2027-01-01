from shift694 import *
from itertools import combinations,product
def subsets(A):
    for k in range(len(A)+1):
        for t in combinations(sorted(A),k):yield frozenset(t)
def solve(p,doc,x,V,block,S=None):
    core=set(doc['coordinates'])
    assert V.isdisjoint(core)
    forbidden={p.chunks[j][0] for j in doc['retained']}
    ids=sorted(j for j,q in p.obs.items() if scope(q) and scope(q)<=V and p.chunks[j][0] not in forbidden and (S is None or j in S))
    base={q for q in p.base if scope(q)<=V}
    final={q for q in p.final if scope(q)<=V}
    local=ImageFront(toggle(x,block),base,final,{j:p.obs[j] for j in p.callers.keys()&set(ids)},[p.chunks[j] for j in ids])
    out={}
    for (c,d),(u,v) in local.effects().items():
        delta=frozenset(ids[j] for j in d)
        m=frozenset(i for i in u if u[i]!=v[i])
        assert len(m)==c[2] and m<=V
        out[c,delta]=m
    return out,local.work
def trial(p,doc,x,V,A):
    w=Work()
    for block in subsets(A):
        out,work=solve(p,doc,x,V,block)
        for k,n in work.items():w.charge(k,n)
        print('response',sorted(block),[(c,sorted(d),sorted(m)) for (c,d),m in sorted(out.items())])
    print('work',len(V),dict(w))
if __name__=='__main__':
    p,doc=instance()
    x=p.witness(p.anchor)
    for V in [{197,2189,290,292,300,301,304,308},{197,2188,2189}|set(range(267,310))]:
        trial(p,doc,x,V,{290,300,301})
