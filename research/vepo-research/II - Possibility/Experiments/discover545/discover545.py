from proj542 import *
from random import Random

def soft(r,g,take):
    return [(r,),(g,)] if take else [(-r,-g)]

def conflict(C,T,order,w):
    reason={TRUE:frozenset()}
    R=[(c,frozenset([j])) for j in order for c in T[j]]+[(c,frozenset()) for c in C]
    while True:
        out=[]
        changed=False
        for c,why in R:
            w.charge('reason',len(c))
            if any(i in reason for i in c):continue
            row=[]
            for i in c:
                if -i in reason:
                    w.charge('merge',len(why)+len(reason[-i]))
                    why=why|reason[-i]
                else:row.append(i)
            if not row:return why
            if len(row)==1:
                reason[row[0]]=why
                changed=True
            else:out.append((row,why))
        if not changed:return None
        R=out

def discover(C,T,order,w):
    result=[]
    while True:
        S=conflict(C,T,order,w)
        if S is None:return result
        assert S
        for j in sorted(S):
            if j in S:
                z=conflict(C,T,sorted(S-{j}),w)
                if z is not None:S=z
        order=[j for j in order if j not in S]
        result.append(sorted(S))

def prove(C,T,W,groups,M,w):
    from cover544 import simplify_units
    seen=set()
    lost=set()
    for S in groups:
        assert S and not seen.intersection(S)
        seen.update(S)
        assert simplify_units(C+[c for j in S for c in T[j]],w) is None
        cost=min(W[j] for j in S)
        opts=[j for j in S if W[j]==cost]
        if len(opts)!=1:return 'tie'
        lost.update(opts)
    z=simplify_units(C+[c for j,t in enumerate(T) if j not in lost for c in t],w)
    if not z:return 'gap'
    fixed,R=z
    free=set(M)-set(map(abs,fixed))
    graph={i:set() for i in free}
    for c in R:
        S=set(map(abs,c))
        for i in S:graph[i].update(S-{i})
    o,_=min_fill(graph,w)
    I=compile_index(free,R,o,w)
    if not I[0]:return 'infeasible'
    x={abs(i):i>0 for i in fixed}|address(I,0,w)
    assert all(satisfies(c,x) for c in C)
    y=x|{TRUE:True}
    assert lost=={j for j,t in enumerate(T) if not all(satisfies(c,y) for c in t)}
    return lost,I[0],x

def main():
    N,M,D,F=frequencies()
    a=Attached(*map(read_snapshot,REFS))
    W=[b*abs(N-2*v) for p,t,r,g,b,v in F if v*2!=N]
    T=[soft(r,g,2*v>N) for p,t,r,g,b,v in F if v*2!=N]
    base=sum(b*min(v,N-v) for p,t,r,g,b,v in F)
    natural=list(range(len(T)))
    shuffled=natural.copy()
    Random(545).shuffle(shuffled)
    for cut in [[(-2006,2005)],[]]:
        C=a.clauses+cut
        for i,o in enumerate([natural,natural[::-1],shuffled,sorted(natural,key=lambda j:-W[j])]):
            w=Work()
            groups=discover(C,T,o,w)
            print('groups',cut,i,groups)
            z=prove(C,T,W,groups,M,w)
            if isinstance(z,str):print('miss',z,dict(w));continue
            lost,count,x=z
            value=objective(F,N,x)
            assert value==base+sum(W[j] for j in lost)
            print('proved',value/N,count,sorted(lost),w['reason'],w['merge'],w['scan'],w['apply'])
if __name__=='__main__':main()
