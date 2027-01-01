from prices699 import *
from array import array
def groups(ix):
    by=defaultdict(list)
    for j in ix.U:
        name,r,b=ix.p.chunks[ix.opts[j][1]]
        by[name].append(b)
    return sorted(by.values(),key=lambda g:(sum(g),g))
def offset(a,b,c):
    assert 0<=b<16384 and 0<=c<64 and 0<=a<32
    return (a<<20)+(c<<14)+b
def compare(ix,P):
    w=Work()
    G=groups(ix)
    assert sum(map(sum,G))+3336<16384 and len(G)+11<32
    support={0}
    for g in G:
        inc=[offset(int(any(s)),sum(v*t for v,t in zip(g,s)),sum(s)) for s in product((0,1),repeat=len(g))]
        nxt=set()
        for t in inc:
            w.charge('states_added',len(support))
            for u in support:
                if len(support)+len(nxt)>=1999900:raise OverflowError('live')
                nxt.add(u+t)
        support=nxt
    assert len(support)==sum(t.bit_count() for t in P.tables[-1].values())
    assert all(read(P.tables[-1],(v>>20,v%16384,(v>>14)%64)) for v in support)
    # Direct mark the minimum price for each proper header pattern, using
    # only the bytes and path counts from the source inventory.
    items=[ix.p.chunks[i+39][2] for i in sorted(A)]
    lo=min(c for c,d in ix.p.effects)
    proper=[offset(lo[0]+int(any(r)),lo[1]+sum(i*j for i,j in zip(items,r)),lo[2]+sum(r))
            for r in product((0,1),repeat=3) if not all(r)]
    flags=array('Q',[0])*(1<<19)
    for u in support:
        w.charge('marks',len(proper))
        for t in proper:
            n=u+t
            flags[n>>6]|=1<<(n%64)
    volume=sum(v.bit_count() for v in flags)
    payloads=[ix.p.chunks[i+39][2] for i in sorted(PAY)]
    count=len({sum(i*j for i,j in zip(payloads,s)) for s in product((0,1),repeat=6)})
    assert count==64 and P.size==volume+count*len(support)
    print('sparse',len(support),volume,count,P.size,dict(w))
PAY=P
if __name__=='__main__':
    ix=Index(*join())
    compare(ix,Prices(ix))
