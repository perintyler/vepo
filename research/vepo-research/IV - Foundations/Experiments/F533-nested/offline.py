def solve(m,r):
    n=2*m
    neighbor=[((1<<(i+1))-1)<<m for i in range(m)]
    neighbor.extend((1<<m)-(1<<i) for i in range(m))
    N=1<<n
    U=[0]*N
    for s in range(1,N):
        U[s]=U[s&(s-1)]|neighbor[(s&-s).bit_length()-1]
    d=[(s&U[s]).bit_count() for s in range(N)]
    out=[d[-1]]
    for _ in range(r-1):
        f=d.copy()
        for s in range(1,N):
            q=s
            while q:
                val=0
                t=q
                while True:
                    if not t&U[t]:
                        forced=(s^q)&U[t]
                        val=max(val,forced.bit_count()+d[s^q^forced])
                    if not t: break
                    t=(t-1)&q
                f[s]=min(f[s],q.bit_count()+val)
                q=(q-1)&s
        d=f
        out.append(d[-1])
    return out
units=sum(2*2**(2*m)+4*(4**(2*m)+3**(2*m)) for m in range(1,5))
assert units<700000
for m in range(1,5):
    v=solve(m,5)
    print(m,v)
    assert v==[m+(m+2*r-2)//(2*r-1) for r in range(1,6)]
print('units',units)
