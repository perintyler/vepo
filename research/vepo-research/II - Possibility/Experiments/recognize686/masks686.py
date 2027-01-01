from outer685 import *
def prepare():
    t=get()
    a=t.a
    S=t.seed|{206,1059,1151,1888}
    V=sizes(a)[0]|{2143,2145,2146,2150,2151}
    ids=sorted(S)
    B={r for r in a.B if scope(r)<=V}
    F={r for r in a.F if scope(r)<=V}
    K=[a.K[i] for i in ids]
    D={i:q for i,q in a.D.items() if i in S}
    pair=Pair(a.x,B,F,D,K)
    assert sum(p.count for p in pair.plans.values())<=512
    masks=defaultdict(set)
    w=Work()
    for c,p in sorted(pair.plans.items()):
        for j in range(p.count):
            x,y,out=pair.witness(c,j)
            m=frozenset(i for i in V if x[i]!=y[i])
            assert len(m)==c[2]
            delta=frozenset(ids[i] for i in out^pair.input)
            masks[c,delta].add(m)
            old=signed(pair.obs,pair.input)
            new=signed(pair.obs,out)
            gaps=[]
            for L,R in [(B,F),(a.B,a.F)]:
                left,_=simplify_units(sorted(L|old),w)
                right,_=simplify_units(sorted(R|new),w)
                forced={abs(t) for t in left if -t in right}
                gaps.append(sorted(m-forced))
            print('required',c,sorted(m),gaps)
    assert masks.keys()==t.goal and all(len(z)==2 for z in masks.values())
    print("cost",dict(w))
    return a,S,masks

def universal(a,S,d,m):
    before={j:a.obs[j] for j in S}
    E=signed(before,a.input)
    final=a.F|signed(before,a.input^d)
    E.update(toggled(q,m) for q in final)
    E.update(a.B)
    for j,r in a.obs.items():
        if j not in S and m&scope(r):
            q=tuple(-i for i in r)
            E.update([q,toggled(q,m)])
    return E
def active():
    a,S,masks=prepare()
    out={}
    w=Work()
    for tag,choices in sorted(masks.items()):
        c,d=tag
        remaining=[]
        for m in sorted(choices,key=sorted):
            Q=universal(a,S,d,m)
            state=simplify_units(sorted(Q),w)
            if state:remaining.append((m,Q))
            print('trial',c,2198 in m,len(Q),state is not None)
        out[tag]=remaining
    print("sweep",dict(w))
    return a,S,out
if __name__=='__main__':active()
