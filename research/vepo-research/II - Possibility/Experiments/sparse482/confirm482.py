from sparse482 import *
W,A,L=Work(),Work(),Work()
names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
rng=Random(482)
for n,t in ts.items():
    M=make(t,C,W)
    r=local(M,A,2)
    if r[0][0]==r[2][0]:continue
    req,loss=events(M,2,saved[n],L)
    masks=list(subsets(M.optional)) if n!=12 else [rng.getrandbits(M.optional.bit_length())&M.optional for _ in range(200)]+[z for b,m,x,q in loss for z in (x,x|(M.optional^m))]
    for x in masks:
        L.charge("verify",sum(map(len,M.roots)))
        scores=[sum(tab[x&m] for m,tab in col) for col in M.roots]
        if n==12:
            d=t.encode(s.encode() for s in assemble(data0,fixed,x) if len(s)==n)
            assert scores==t.direct(d)
        for b in (0,1,2):
            q=sum(1<<i for i,v in enumerate(scores) if v<=min(scores)+b)
            applicable=[z for u,m,y,z in loss if u==b and x&m==y]
            L.charge('check',len(loss)+len(req))
            assert all(z&q==q for z in applicable)
            assert q in applicable or any(z&q==z for z in req)
    L.charge('masks',len(masks))
print(dict(L),dict(W))
