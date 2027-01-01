from kernel272 import *

def leaf(S,Z,w):
    n=prod(x.bit_count()for x in S)
    assert n<=4096
    w.charge("maps",n)
    V=[x for x in product(*(list(indices(q))for q in S))if active(x,Z,0)]
    assert V
    d=list(residual(S))
    limit=len(V)*(len(V)-1)//2
    assert limit<=2000000
    w.charge("distance",limit*len(d))
    best=[len(S)+1]*len(V)
    best[0]=0
    left=set(range(len(V)))
    peak=1
    while left:
        i=min(left,key=best.__getitem__)
        peak=max(peak,best[i])
        left.remove(i)
        for j in left:
            best[j]=min(best[j],sum(V[i][p]!=V[j][p]for p in d))
    return peak

def free(Z):return union(m for T in Z.values()for m in T.values())
def decide(Z,g,b):
    return {ij:{ab:(0 if b and m&g else m&~g) for ab,m in T.items()if b or not m or m&~g}for ij,T in Z.items()}

def spectrum(S,Z,w,cache=True):
    book={}
    def visit(S,Z,F,depth):
        w.charge("calls",1,100000)
        assert depth<256
        Q,_=contract(S,Z,0,F,w)
        T={ij:t for ij,t in reduced(Q,Z).items()if t}
        H=free(T)
        assert not H&~F
        key=Q,tuple(sorted((ij,tuple(sorted(t.items())))for ij,t in T.items()))
        if key in book:
            out=book[key]
            w.charge('hits',1)
        else:
            w.charge("states",1,50000)
            if not H:
                out={leaf(Q,T,w):1}
            else:
                sig=defaultdict(int)
                for i,m in enumerate(m for t in T.values()for m in t.values()):
                    w.charge("effect",m.bit_count())
                    for b in bits(m):sig[b]|=1<<i
                pivot=max(sig,key=lambda b:(sig[b].bit_count(),-b))
                g=union(b for b in sig if sig[b]==sig[pivot])
                out=Counter()
                for b,n in [(False,1),(True,(1<<g.bit_count())-1)]:
                    for k,z in visit(Q,decide(T,g,b),H^g,depth+1).items():out[k]+=n*z
            assert sum(out.values())==1<<H.bit_count()
            if cache:
                w.charge('stored',sum(map(len,T.values())),850000)
                book[key]=out
        return {k:n<<(F^H).bit_count()for k,n in out.items()}
    return dict(sorted(visit(S,Z,free(Z),0).items()))

def original(args):
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for a,folder in zip(['transfer139','midpoint174','history118'],args,strict=True):
        ix=json.loads((root/a/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        raw=scan_once([data[r]for r in refs],w)
        S,A,Z,keys,defs=explain(raw,w)
        Q,_=contract(S,Z,0,free(Z),w)
        T={ij:t for ij,t in reduced(Q,Z).items()if t}
        H=incidence(T)
        print('model',label,len(keys),sum(map(len,H)),len(H),w,flush=True)
        yield label,Q,T,w

if __name__=='__main__':
    for label,Q,T,w in original(sys.argv[1:]):
        F=free(T)
        Z={ij:{ab:0 for ab in t}for ij,t in T.items()}
        print('full',leaf(Q,Z,w))
        if label=="B":
            print(residual(Q))
            for ij,t in sorted(T.items()):print(ij,[(a,b,m.bit_count())for (a,b),m in t.items()])
            continue
        h=spectrum(Q,T,w)
        print('spectrum',label,h,w,flush=True)
        assert sum(h.values())==1<<F.bit_count()
        if w["calls"]<=5000:
            w2=Work()
            assert h==spectrum(Q,T,w2,False)
            print('uncached',w2)
