from capacity168 import *
from itertools import accumulate
from operator import or_
def paths(n,rows,optimal,w,covers=True):
    R=terms(rows)
    m=len(R)
    groups0=groups(n,R)
    code={sum((bool(i&r)<<k)|(bool(i&s)<<(k+m)) for k,(v,r,s) in enumerate(R)):i for i in groups0}
    assert len(code)==len(groups0)
    def bill(x):return sum(R[b.bit_length()-1][0] for b in bits(x&(x>>m)))
    def children(x):
        possible=sorted({q&~x for q in code if q&~x},key=lambda v:(v.bit_count(),v))
        keep=[]
        for r in possible:
            if covers:
                w.charge('coverage',len(keep))
                if any(not k&~r for k in keep):continue
            keep.append(r)
        return [x|z for z in keep]
    total=list(accumulate(optimal))
    @cache
    def visit(x):
        w.charge('states',1,200000)
        w.charge('class',len(code))
        batch=union(i for q,i in code.items() if not q&~x)
        rank=batch.bit_count()
        cost=bill(x)
        if rank==n:
            graph[x]=(batch,rank,cost,[],0)
            return rank,cost,0
        peak=10**18
        adj=[]
        for y in children(x):
            w.charge('edges',1,2000000)
            size,z,p=visit(y)
            assert size>rank
            jump=z-optimal[rank+1]
            area=(size-rank)*z-total[size]+total[rank]
            peak=min(peak,max(jump,p))
            adj.append((y,jump,area))
        graph[x]=(batch,rank,cost,adj,peak)
        return rank,cost,peak
    graph={}
    K=visit(0)[2]
    visit.cache_clear()
    def best(limit):
        choice={}
        for x,(batch,rank,cost,adj,peak) in graph.items():
            if peak>limit:continue
            w.charge('price',len(adj))
            choice[x]=min((area+choice[y][0],max(jump,choice[y][1]),y)
                          for y,jump,area in adj if jump<=limit and y in choice) if adj else (0,0,None)
        x=0
        seq=list(bits(graph[0][0]))
        while choice[x][2]!=None:
            y=choice[x][2]
            add=graph[y][0]^graph[x][0]
            first=next(i&-i for q,i in code.items() if (x|q)==y)
            seq.append(first)
            seq.extend(bits(add^first))
            x=y
        assert sorted(seq)==list(bits((1<<n)-1))
        return (choice[0][1],choice[0][0]),seq
    out=best(K),best(10**18)
    graph.clear()
    return out
def evaluate(seq,rows,optimal):
    positions={i:j for j,i in enumerate(seq,1)}
    choose=[]
    for c,a,b in rows:
        def first(mask):return min((positions[i] for i in bits(mask)),default=len(seq)+1)
        choose.append((c,a if first(a)>=first(b) else b))
    gaps=[]
    for x,v in zip(accumulate(seq,or_,initial=0),optimal,strict=True):
        val=cost(x,rows)
        assert val==sum(c for c,t in choose if t&x) and val>=v
        gaps.append(val-v)
    return max(gaps),sum(gaps)
def greedy(n,rows):
    x=0
    Q=groups(n,terms(rows))
    seq=[]
    for _ in range(n):
        v,i=min((cost(x|(y&-y),rows),y&-y) for q in Q if (y:=q&~x))
        seq.append(i)
        x|=i
    return seq
def run():
    for t,n,p,rows in graphs():
        w=Work()
        L=[v for v,c,m in ranks(compile_cost(n,rows,w),w)]
        b=Work()
        try:
            solutions=paths(n,rows,L,b)
            for score,seq in solutions:assert score==evaluate(seq,rows,L)
            print(t,solutions[0][0],solutions[1][0],evaluate(greedy(n,rows),rows,L),dict(b),flush=True)
        except OverflowError as err:print(t,err,dict(b))
if __name__=='__main__':run()
