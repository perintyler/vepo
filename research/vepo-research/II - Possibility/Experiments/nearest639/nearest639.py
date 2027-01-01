from double638 import *
from caller_diagrams import Diagram,inverter,compact
from collections import defaultdict
from math import comb

def scope(row):return frozenset(abs(t) for t in row if abs(t)!=TRUE)
def toggled(row,S):return tuple(-t if abs(t) in S else t for t in row)
def toggle(x,S):return {i:(not b if i in S else b) for i,b in x.items()}
def transversal(bad,w):
    result={frozenset()}
    for row in bad:
        nxt=set()
        for S in result:
            for i in scope(row):
                w.charge('hit',1,200000)
                nxt.add(S|{i})
        result=set()
        for S in sorted(nxt,key=lambda s:(len(s),sorted(s))):
            w.charge('minimal',len(result))
            if not any(T<=S for T in result):result.add(S)
    return result
def visit(dag,x,u):
    while u>1:
        i,l,h=dag.nodes[u]
        u=h if x[i] else l
    return bool(u)
def family(V,C,G,D,program,w,full=False):
    assert len(G)<=10
    if not full:
        assert [c for c,P in program]==G
        assert all(-t not in g for c,P in program for t in P for g in G)
    nb=defaultdict(set)
    incid=defaultdict(set)
    for row in C+G:
        for i in scope(row):
            nb[i].update(scope(row))
            incid[i].add(tuple(row))
    obs=defaultdict(set)
    for pair in D.values():
        for i in scope(pair):
            nb[i].update(scope(pair))
            obs[i].add(tuple(pair))
    dag=Diagram(max(V))
    inv=inverter(dag)
    def restrict(u,rows):
        for row in rows:
            w.charge('row',len(row))
            clause=0
            for t in row:
                v=int(t>0) if abs(t)==TRUE else dag.literal(t)
                clause=dag.apply(clause,v,True)
            u=dag.apply(u,clause)
            if u==0:break
        return u
    def conditions(S):
        for row in sorted(set().union(*(incid[i] for i in S)),key=lambda r:(len(r),r)):
            yield toggled(row,S)
        for pair in sorted(set().union(*(obs[i] for i in S))):
            yield tuple(-t for t in pair)
            yield tuple(-t for t in toggled(pair,S))
    roots=defaultdict(int)
    for take in product([False,True],repeat=len(G)):
        bad=[c for flag,c in zip(take,G) if flag]
        good=[c for c in G if c not in bad]
        forced=tuple(-t for c in bad for t in c)
        if refuted(C+good,[forced],w)[0]:continue
        w['parts']+=1
        hits=transversal(bad,w)
        k=min(map(len,hits))
        bound=k+1 if full else len({abs(t) for c,P in program if c in bad for t in P})
        if not full:assert k<=bound<=k+1
        cond=restrict(1,[(t,) for t in forced]+good)
        pool=set()
        for S in hits:
            if len(S)>bound:continue
            w['unrestricted']+=1
            pool.add(S)
            if len(S)<bound:
                w['unrestricted']+=len(V)-len(S)
                for i in sorted(set().union(*(nb[t] for t in S))-S):
                    w.charge('neighbor',1,200000)
                    pool.add(S|{i})
        w.charge('pool',len(pool),200000)
        cover=0
        for S in sorted(pool,key=lambda s:(len(s),sorted(s))):
            u=cond if len(S)==k else dag.apply(cond,inv(cover))
            term=restrict(u,conditions(S))
            if not term:continue
            if len(S)==k:cover=dag.apply(cover,term,True)
            roots[S]=dag.apply(roots[S],term,True)
    w.update(created=len(dag.nodes),operations=len(dag.ops))
    inv.cache_clear()
    out,roots=compact(dag,roots)
    support=0
    for u in roots.values():support|=out.supports[u]
    w.update(roots=len(roots),nodes=len(out.nodes),support=support.bit_count(),
             largest=max((out.supports[u].bit_count() for u in roots.values()),default=0))
    return out,roots

def run():
    laws=guards()
    for pair,V,C,E,D,M in formulas():
        G=laws[pair]
        if not G:continue
        for j,F in enumerate([C,C+E]):
            w=Work()
            seq,f=search(F,D,G,w)
            assert not f
            r=len({abs(t) for c,P in seq for t in P})
            w=Work()
            try:
                dag,roots=family(V,F,G,D,seq,w)
                for m in M:
                    x={i:i in m for i in V}
                    assert [s for s,u in roots.items() if visit(dag,x,u)]==[frozenset()]
                print('success',*pair,j,len(V),r,sum(comb(len(V),i) for i in range(r+1)),dict(w),Counter(map(len,roots)))
            except (OverflowError,AssertionError) as e:print('failed',*pair,j,type(e).__name__,str(e),dict(w))
if __name__=='__main__':run()
