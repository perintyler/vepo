from dd665 import *
from products import bits as iterbits
def sweep(C,T,w):
    support=set().union(*C)
    degree=Counter(r for c in C for r in c)
    order=[r for group,rows in components(C) for r in sorted(group,key=lambda r:(-degree[r],r))]
    assert set(order)==support
    hits=defaultdict(int)
    cuts=sorted(C,key=sorted)
    for i,c in enumerate(cuts):
        for r in c:hits[r]|=1<<i
    left=0
    future={}
    for r in reversed(order):future[r]=left;left|=hits[r]
    states={left:(1,0,1,0)}
    peak=1
    for i,r in enumerate(order):
        out={}
        suffix=set(order[i+1:])
        w.charge('compares',len(cuts)**2*2)
        # normalize all suffixes to their first identical representative and remove supersets
        active={1<<j:e&suffix for j,e in enumerate(cuts) if e&suffix}
        canon={}
        dominated={}
        for bit,e in active.items():
            canon[bit]=min(b for b,v in active.items() if v==e)
            dominated[bit]=sum(b for b,v in active.items() if v<e)
        cache={}
        for pending,(n,k,t,x) in states.items():
            for b in [0,1]:
                w.charge('arcs',1,400000)
                q=pending&~hits[r] if b else pending
                if q&~future[r]:continue
                if q not in cache:
                    w.charge('normalize',q.bit_count())
                    cache[q]=sum({canon[bit] for bit in iterbits(q) if not q&dominated[bit]})
                q=cache[q]
                if q not in out:w.charge('states',1,150000)
                total,cost,ties,y=out.get(q,(0,len(T)+1,0,0))
                if k+b<cost:cost,ties,y=k+b,t,x|(b<<i)
                elif k+b==cost:ties+=t
                out[q]=(total+n,cost,ties,y)
        states=out
        peak=max(peak,len(states))
    assert states.keys()=={0}
    n,k,t,x=states[0]
    z={r for i,r in enumerate(order) if x>>i&1}
    assert len(z)==k and all(z&c for c in C)
    return (n,k,t),z,peak
def validate():
    data=dict(data665())|dict(data665("more"))
    prev=readresults()
    for p,V,B,T,D in trials():
        C=data[p]
        assert all(any(e<=c for e in C) for c in prev[p])
        w=Work()
        actual,z,peak=sweep(C,T,w)
        assert actual==count(C,Work())
        print('compare',p,actual,peak,dict(w))
        print('choice',json.dumps([p,sorted(z)]))

if __name__=='__main__':validate()
