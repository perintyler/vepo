from itertools import combinations_with_replacement
if not __debug__: raise RuntimeError
def rank(cols,mask):
    span={0}
    for i,v in enumerate(cols):
        if mask>>i&1: span|={x^v for x in span}
    return len(span).bit_length()-1

count=0
for cols in combinations_with_replacement(range(1,8),5):
    weights=[2,3,1,4,2]
    ranks=[rank(cols,x) for x in range(32)]
    weighted=[sum(ranks[x&sum(1<<i for i,w in enumerate(weights) if w>=t)] for t in range(1,5))
              for x in range(32)]
    def mobius(f):
        a=f.copy()
        for i in range(5):
            for m in range(32):
                if m>>i&1: a[m]-=a[m^(1<<i)]
        return a
    raw,valued=mobius(ranks),mobius(weighted)
    for m in range(1,32):
        smallest=min(w for i,w in enumerate(weights) if m>>i&1)
        connected=not any(x and x!=m and x&m==x and ranks[x]+ranks[x^m]==ranks[m] for x in range(32))
        assert bool(raw[m])==connected
        assert valued[m]==smallest*raw[m]
        assert (-1)**(m.bit_count()-ranks[m])*raw[m]>=0
        count+=1
print("rank restrictions",count)
