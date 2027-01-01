from itertools import permutations,accumulate,product
from random import Random
from operator import or_
from collections import Counter
from products import bits
work=Counter()
def release(H,x):
    q=1<<len(H)
    size=[0]*q
    weight=[0]*q
    for b in bits(x):
        size[sum(1<<i for i,(m,v) in enumerate(H) if m&b)]+=1
    for i,(m,v) in enumerate(H):
        weight[1<<i]=v
    for b in bits(q-1):
        for c in range(q):
            if c&b:
                size[c]+=size[c^b]
                weight[c]+=weight[c^b]
    dp=[0]*q
    for c in range(1,q):
        dp[c]=min(dp[c^b]+weight[c]*(size[c]-size[c^b]) for b in bits(c))
    work['masks']+=q
    work['steps']+=2*len(H)*(q+x.bit_count())
    assert work['masks']<=1000000 and work['steps']<=20000000
    return dp[-1]
def conditional(H,x,s):
    rem=x^s
    return release(H,s)+sum(v for m,v in H if m&s)*rem.bit_count()+release([(m,v) for m,v in H if not m&s],rem)
def oracle(H,x):
    best={}
    for perm in permutations(bits(x)):
        seq=list(accumulate(perm,or_,initial=0))
        val=sum(v for z in seq for m,v in H if z&m)
        work['oracle']+=len(seq)*len(H)
        for s in seq:best[s]=min(best.get(s,val),val)
    return best
if __name__=='__main__':
    rng=Random(15101)
    for n in range(1,8):
        x=(1<<n)-1
        for k in range(15):
            H=[(rng.randrange(x+1),rng.randrange(10)) for _ in range(k%7)]
            for s,v in oracle(H,x).items():
                assert conditional(H,x,s)==v
                work['checked']+=1
    print(work)
    print('12 on 151',release([((1<<151)-(1<<i),i+1) for i in range(12)],(1<<151)-1),work)
    H=[(1,-1)]
    assert release(H,3)==-1 and oracle(H,3)[0]==-2
    print('signed gap',-1,-2)
