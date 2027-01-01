def mask(n): return (1<<n)-1
def cost(m,X,Y,A,B):
    # zero-based coordinates, A/B restricted to first queries
    if A.bit_length()>(B&-B).bit_length()-1 and B: return (X.bit_count()+Y.bit_count())
    force_a=(mask(m)^((B&-B)-1))&~X if B else 0
    force_b=mask(A.bit_length())&~Y
    free_a=mask(m)&~(X|force_a)
    free_b=mask(m)&~(Y|force_b)
    live_a=free_a&-(free_b&-free_b)
    live_b=free_b&mask(free_a.bit_length())
    return (X|force_a|live_a).bit_count()+(Y|force_b|live_b).bit_count()
def prices(k,X,Y):
    blocks=[mask(k)<<(k*i) for i in range(3)]
    return [cost(3*k,X,Y,X&a,Y&b) for a in blocks for b in blocks]
def claim(k):
    return min(4*k,3*k+(k+2)//3+2)

units=12*9*(64+4096+64)+6*4**6
assert units<750000
for k in (1,2):
    n=1<<(3*k)
    opt=min(max(prices(k,x,y)) for x in range(n) for y in range(n))
    assert opt==claim(k)
    print('all first batches',k,opt)
for k in range(1,65):
    c=(k+2)//3
    if k<3:
        X,Y=mask(k)<<(2*k),mask(k)
    else:
        X=(1<<(3*k-1))|(1<<(k-1))|(mask(c)<<(2*k-c))
        Y=1|(1<<(2*k))|(mask(c)<<k)
    p=prices(k,X,Y)
    assert max(p)==claim(k)
    if k<=9 or k==64: print(k,p,max(p),4*k)
# Every partial first observation at n=3, compare relevant coordinates
# to the union of elementary sensitivities over all compatible completions.
from itertools import product
def flag(m,v):
    b=v>>m
    return bool(b) and (v&mask(m)).bit_length()>=(b&-b).bit_length()
for tern in product((-1,0,1),repeat=6):
    S=sum(1<<i for i,a in enumerate(tern) if a>=0)
    V=sum(1<<i for i,a in enumerate(tern) if a==1)
    unknown=mask(6)^S
    relevant=0
    t=unknown
    while True:
        for i in range(6):
            if flag(3,t|V)!=flag(3,(t|V)^(1<<i)): relevant|=1<<i
        if not t: break
        t=(t-1)&unknown
    assert cost(3,S&7,S>>3,V&7,V>>3)==(S|relevant).bit_count()
print('units',units)
