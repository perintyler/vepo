from frontier265 import *
def oracle(raw,X,Y,F,M,w):
    D,_,_=raw
    S,A,u,t=derive(raw,F,M,w)
    x,y=[tuple(next(a for a in indices(m)if row[a]==row[j])for row,m in zip(D,S))for j in (X,Y)]
    Q=sorted(partition(S,A,w),key=lambda U:not inside(x,U))
    assert len(Q)==2 and inside(y,Q[1])
    L,R=Q
    if sum(not a&b for a,b in zip(L,R))>3:return False
    d,n,get=distance(L,R,A,w)
    if d>3:return False
    a,b=get(0)
    trip=walk(x,a,L,A,w)+walk(b,y,R,A,w)
    assert trip[0]==x and trip[-1]==y and all(inside(z,S)and valid(z,u,t)for z in trip)
    assert max(hamming(p,q)for p,q in zip(trip,trip[1:]))==3
    w.charge('stages',len(trip))
    return True
def run(label,raw,base,extra,w):
    root=sum(1<<i for i in base)
    def test(z):
        F=root|sum(1<<i for i,q in zip(extra,z)if q)
        M=root|sum(1<<i for i,q in zip(extra,z)if q==2)
        ans=oracle(raw,min(base),max(base),F,M,w)
        print('query',label,''.join(map(str,z)),int(ans),flush=True)
        return ans
    P,N=frontier(len(extra),test,w)
    def tally():
        n=0
        for z in product(range(3),repeat=len(extra)):
            w.charge('cover',len(P)+len(N))
            a=any(le(p,z)for p in P)
            b=any(le(z,q)for q in N)
            assert a!=b
            n+=a
        return n
    print('summary',label,extra,P,N,tally(),w)
if __name__=='__main__':
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={}
    groups=[]
    for runname,folder in zip(['transfer139','midpoint174'],sys.argv[1:],strict=True):
        ix=json.loads((root/runname/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    refs=sorted(data,key=hist.index,reverse=True)
    print('ids',[hist.index(r)for r in refs])
    w=Work()
    raw=scan_once([data[r]for r in refs],w)
    print('scan',w)
    for label,G in zip('AB',groups):
        base=[i for i,r in enumerate(refs)if r in G]
        extra=[i for i,r in enumerate(refs)if r not in G]
        w=Work()
        try:run(label,raw,base,extra,w)
        except Exception:
            print('error',w,flush=True)
            raise
