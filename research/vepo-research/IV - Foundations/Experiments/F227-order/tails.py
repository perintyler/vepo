from math import log,exp,floor
ops=0
def step(n=1):
    global ops
    assert ops+n<=150000
    ops+=n
for b in range(2,14):
    for k in range(2,b+1):
        # truncated identity plus a parity bit on k coordinates
        d=2*(k//2)
        size=2**min(b,max(k,b-1))
        step(size)
        vectors=[1<<i for i in range(b if k==b else b-1)]
        if k<b:vectors.append((1<<k)-1)
        W=[(i+1)/b for i in range(b)]
        moment=sum(sum(w*(1-2*((x&v).bit_count()%2)) for w,v in zip(W,vectors))**d for x in range(size))/size
        assert moment<=(b*d)**(d/2)
print('moments',ops)
for j in range(6,100):
    b=2**j
    for k in sorted({2,3,4,b//2,b,b//4,2**(j//2)}):
        for delta in (.1,.25,.5):
            if b*delta**2<64:continue
            step()
            d=max(2,2*floor(k*delta**2/16))
            assert d<=k
            # even moment bound
            ratio=d*log(delta**2*b/d)/2/(k*log(exp(1)*b/k))
            assert ratio>=delta**2/128
print('tail checks',ops)
