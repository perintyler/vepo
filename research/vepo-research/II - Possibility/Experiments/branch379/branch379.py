from extra378 import *
from visit_proof import reachable
def choose(O,C,Q,w):
    freq=Counter(abs(x)for c in C for x in c)
    G={v:set()for v in freq}
    for c in C:
        if len(c)==2 and c[0]<0<c[1]:G[-c[0]].add(c[1])
    reach=reachable(G,Work())
    w.charge("reach",sum(map(len,reach.values())))
    back=Counter(i for row in reach.values()for i in row)
    allowed=freq.keys()-Q
    candidates=set(sorted(allowed,key=lambda v:(-freq[v],v))[:12])
    candidates.update(sorted(allowed,key=lambda v:(-min(len(reach[v]),back[v]),v))[:12])
    n=sum(map(len,C))
    def branch(x):
        F=units(C,{x},w)
        if F is None:return n,None
        D=[tuple(i for i in c if -i not in F)for c in C if not F.intersection(c)]
        w.charge('residual',n)
        return n-sum(map(len,D)),(F,D)
    def score(v):
        a,A=branch(v);b,B=branch(-v)
        return (a+1)*(b+1),min(a,b),-v,A,B
    return max(score(v)for v in sorted(candidates))
def refine(O,C,Q,w,path=(),split=False):
    if not split:
        w.charge('calls',1,32)
        wk=Work()
        try:ans=compute(O,C,Q,wk)
        except OverflowError:ans=None
        for k in ['apply','nodes','roots','hops','remove']:w.charge(k,wk[k])
        print('bucket',path,wk['apply'],wk['peak'],ans is not None,flush=True)
        if ans is not None or len(path)>=5:return ans
    score,m,neg,A,B=choose(O,C,Q,w)
    print("fork",path,-neg,score,m,flush=True)
    counts=Counter()
    for sign,child in [(1,A),(-1,B)]:
        if child is None:continue
        F,R=child
        G={v:set()for v in set(O)-set(map(abs,F))}
        for c in R:
            assert len(c)>1
            S=set(map(abs,c))
            for i in S:G[i].update(S-{i})
        order,_=min_fill(G,w)
        K=refine(order,R,Q&set(order),w,path+(-neg*sign,))
        if K is None:return None
        for S,n in K.items():counts[S|(F&Q)]+=n
    return counts
def run():
    evidence();M=control()
    P=classify();V,C,rep,R,L=data()
    assert all(rep[i]==i for i in P)
    w=Work();counts=Counter()
    expected=[1769,1757,1768,1764,1771,1759,None,None,1562]
    for j,(row,F,D,O,t)in enumerate(parts(rep,R,w)):
        print("path",j,row,len(F),len(D),t,flush=True)
        m=refine(O,D,set(P)&set(O),w,split=expected[j]is None)
        if m is None:
            print("missing",j,w);return
        for S,n in m.items():
            code=sum(1<<k for k,v in enumerate(P)if v in S|F)
            counts[code]+=n
        z=sum(m.values()).bit_length()
        assert expected[j]in [None,z]
        print("mass",j,len(m),z,w['apply'],flush=True)
    assert j==8
    extra=sum(counts.values());N=sum(M.values())
    Z=Counter(M)+counts
    print("work",w)
    print('total',extra+N)
    print('extra',extra)
    print('ratio',extra/N,'share',extra/(extra+N))
    print('width2',1-sum(v*v for v in Z.values())/(extra+N)**2)
    print('added',json.dumps(counts,sort_keys=True))
if __name__=='__main__':run()
