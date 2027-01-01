import math,itertools,sys,random
from collections import Counter,defaultdict
from functools import cache
W=(143,187,187)
counter=Counter()
def step(k,t=1):
    assert counter.total()+t<=5000000
    counter[k]+=t
def ceildiv(x,y):return -(-x//y)
def alphabet(L):
    # 3 denotes both dead, charged pessimistically as first-only
    return L if L<3 else 1
def update(pool,i,p,budget):
    blocks=[]
    nxt=Counter()
    for z,k in sorted(pool.items()):
        step('group')
        a,b,t=p[0],p[1],sum(p)
        cuts=[0,k*a//t,k*(a+b)//t,k]
        for j in range(3):
            step('split')
            z1=z+(W[i] if i==j else 0)
            n=cuts[j+1]-cuts[j]
            if not n or z1>budget:continue
            blocks.append((z,cuts[j],n,j,z1,nxt[z1]))
            nxt[z1]+=n
    return nxt,blocks
def encode(word,p,K,budget):
    pool={0:K}
    history=[]
    for L in word:
        pool,blocks=update(pool,alphabet(L),p,budget)
        assert pool
        history.append(blocks)
    u,h=min(pool),0
    for blocks in reversed(history):
        for z,start,n,j,z1,end in blocks:
            step('undo')
            if z1==u and end<=h<end+n:
                u,h=z,start+(h-end)
                break
        else:raise AssertionError()
    assert u==0 and h<K
    return h
def decode(p,K,budget,index):
    if not 0<=index<K:index=0
    pool={0:K}
    z=0
    while pool:
        k=pool[z];t=sum(p)
        j=0 if index<k*p[0]//t else 1 if index<k*(p[0]+p[1])//t else 2
        L=yield j
        pool,blocks=update(pool,alphabet(L),p,budget)
        for v,start,n,act,w,end in blocks:
            step('redo')
            if v==z and start<=index<start+n:
                assert act==j
                z,index=w,end+index-start
                break
        else:break
    while True:yield 0
def trial(word,p,K,B,wrong=False):
    h=encode(word,p,K,B)
    ctrl=decode(p,K,B,h if not wrong else 0)
    j=next(ctrl);loss=0
    for v in word:
        assert j in (0,1,2)
        loss+=W[j] if v==j else 0
        j=ctrl.send(v)
    if not wrong:assert loss<=B
    return loss
@cache
def row(n,m,j,t):
    step('term',min(n,m)+1)
    assert row.cache_info().currsize<395000
    return tuple(math.comb(n,r)*j**r*(t-j)**(n-r) for r in range(min(n,m)+1))
def setup(M,B):
    # Grid of (j/M,(M-j)/(2M),(M-j)/(2M)).
    denom=(2*M)**M
    table=[]
    # At most this many distinct loss scores ≤B
    H=sum(1+(B-143*r)//187 for r in range(B//143+1))
    for u in range(M+1):
        best=0
        for j in range(M+1):
            step('grid')
            A=row(u,B//143,2*j,2*M)
            R=row(M-u,B//187,M-j,2*M)
            cum=list(itertools.accumulate(R))
            step('convolve',len(A)+len(R))
            mass=sum(v*cum[min(len(R)-1,(B-143*r)//187)] for r,v in enumerate(A))
            if mass>best:
                best=mass;p=(2*j,M-j,M-j)
        assert best>0
        table.append((p,ceildiv((1+3*H*M)*denom,best)))
    row.cache_clear()
    return table
if __name__=='__main__':
    rng=random.Random(186)
    if sys.argv[1]=='zero':
        K=1
        for M in range(1,257):
            K=ceildiv(3*K,2)
            if M in (1,2,3,4,5,6,8,16,64,96,256):
                seq=itertools.product(range(4),repeat=M) if M<=5 else ([rng.randrange(4) for i in range(M)] for _ in range(30))
                for word in seq:trial(word,(1,1,1),K,0)
                print(M,(K-1).bit_length(),M*math.log2(1.5),K,counter)
    else:
        m=int(sys.argv[1])
        for D in (12,32,48):
            B=D*m
            t=setup(m,B)
            b=(sum(k for p,k in t)-1).bit_length()
            mx=loss=0
            for u in range(m+1):
                w=[0]*u+[rng.choice((1,2,3)) for _ in range(m-u)]
                rng.shuffle(w)
                p,k=t[u]
                mx=max(mx,trial(w,p,k,B))
                loss=max(loss,trial(w,p,k,B,True))
            print(m,D,b,max(k.bit_length() for p,k in t),mx,loss,counter,flush=True)

