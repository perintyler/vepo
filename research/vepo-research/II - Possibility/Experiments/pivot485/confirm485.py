from react485 import *
root=Path(__file__).parent
S=ast.literal_eval([s.split(' ',2)[2] for s in (root/'react.log').read_text().splitlines() if s.startswith('plan ')][-1])
W,L=Work(),Work()
names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
rows={}
gain=0
for n,mask in S.items():
    t=ts[n]
    M=make(t,C,W)
    E=sum(M.prices[i] for i in select(M,L))
    gain+=E-cost(M.prices,mask)
    rows[n]=[]
    for x in subsets(M.optional):
        d=t.encode(u.encode() for u in assemble(data0,fixed,x) if len(u)==n)
        scores=t.direct(d)
        loss=min(v for i,v in enumerate(scores) if mask>>i&1)-min(scores)
        assert loss<=2
        if loss:rows[n].append((M.optional,x,loss))
    print(n,E-cost(M.prices,mask),len(rows[n]),max(r[2] for r in rows[n]))
def common(m,x,n,y):return not m&n&(x^y)
peak=1
for i,j in combinations(rows,2):
    for m,x,a in rows[i]:
        for n,y,b in rows[j]:
            L.charge("pairs",1)
            if common(m,x,n,y):
                assert a+b==2
                peak=2
                for k in rows:
                    if k>j:
                        L.charge("extend",len(rows[k]))
                        assert all(not common(m|n,x|y,f,z) for f,z,c in rows[k])
assert peak==2 and gain==947
print(gain,dict(L),dict(W))
