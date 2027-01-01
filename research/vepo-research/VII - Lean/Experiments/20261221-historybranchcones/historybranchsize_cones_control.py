"""Check both comparable cones and their intersection."""
def size(n,k):
    return n+2**n+1-2**k-2**(n-k)


def run(where,build=False):
    count=0
    for n in range(9):
        for s in range(1<<n):
            down={t for t in range(1<<n) if not t&~s}
            up={t for t in range(1<<n) if not s&~t}
            k=s.bit_count()
            assert len(down)==2**k and len(up)==2**(n-k)
            assert down&up=={s}
            assert size(n,k)==n+(1<<n)-len(up|down)
            count+=1
    print(count,"cone pairs")
