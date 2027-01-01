"""Trusted receipt kernel, also explicit validation variant."""
from math import isqrt
from collections import Counter
from random import Random
import sys

left=600000
def pay(n):
    global left
    if n>left or n<0:raise RuntimeError('prior cap')
    left-=n

def sectors(d,receipts,W,check):
    T=1<<d
    if not 0<W<=T or W&(W-1):raise ValueError('lanes')
    pay(4*T//W)
    maps=[[0]*(T//W) for _ in range(4)]
    labels={} if check else None
    expanded=duplicates=0
    for x,free in receipts:
        pay(1)
        if not (0<=x<T and 0<=free<T and free.bit_count()<=2):
            raise ValueError('invalid')
        kind=free.bit_count()+1
        sub=free
        repeated=None
        while True:
            pay(1)
            u=x^sub
            w,j=divmod(u,W)
            bit=1<<j
            prior=bool(maps[0][w]&bit)
            if repeated is None:repeated=prior
            if prior!=repeated or (prior and not maps[kind][w]&bit):
                raise ValueError('incompatible')
            if check and prior and labels[u]!=free:raise ValueError('incompatible')
            if check:labels[u]=free
            maps[0][w]|=bit
            maps[kind][w]|=bit
            expanded+=1
            if not sub:break
            sub=(sub-1)&free
        duplicates+=repeated
    return maps,(len(receipts),expanded,duplicates)

def fixed(row,W,T):
    return {i for i in range(T) if row[i//W]>>(i%W)&1}

def predicates(d,maps,W,mode):
    T=1<<d
    H,S,_,_=maps
    mask=(1<<W)-1
    r=isqrt(d-1)+1
    count=Counter()
    def op(k,n):
        pay(n)
        count[k]+=n
    out=[]
    partners=[]
    for i in range(d):
        j=1<<i
        if j<W:
            op('setup',3)
            partners.append((j,mask//(1+(1<<j))))
        else:
            op('setup',1)
            partners.append((j//W,None))
    for w in range(T//W):
        op('init',4)
        all_seen=(~H[w]|S[w])&mask
        terms=[]
        for j,lo in partners:
            if lo is None:
                op('other',3)
                index=w^j
                a,b=H[index],S[index]
            else:
                op('swap',12)
                a=((H[w]>>j)&lo)|((H[w]&lo)<<j)
                b=((S[w]>>j)&lo)|((S[w]&lo)<<j)
            op('and',1)
            all_seen&=a
            terms.append(b)
        if mode=='carry':
            buckets=[terms]+[[] for _ in range(d.bit_length())]
            digits=[]
            for i in range(d.bit_length()):
                b=buckets[i]
                while len(b)>=3:
                    op('full',5)
                    x,y,z=b.pop(),b.pop(),b.pop()
                    t=x^y
                    b.append(t^z)
                    buckets[i+1].append((x&y)|(t&z))
                if len(b)==2:
                    op('half',2)
                    x,y=b
                    digits.append(x^y)
                    buckets[i+1].append(x&y)
                else:digits.append(b[0] if b else 0)
            assert not any(buckets[-1])
        else:
            digits=[0]*d.bit_length()
            for term in terms:
                for i,x in enumerate(digits):
                    op('half',2)
                    digits[i],term=x^term,x&term
                    if not term:break
                assert term==0
        # LSB first. An unequal higher bit supersedes the lower comparison.
        at_least=mask
        for i,x in enumerate(digits):
            op('threshold',1)
            if r>>i&1:at_least&=x
            else:at_least|=x
        op('final',2)
        out.append(at_least|all_seen)
    return out,count

def totals(maps,labels):
    pay(8*len(labels))
    counts=[];pred=[]
    for i,row in enumerate(maps[1:]):
        size=sum(x.bit_count() for x in row)
        assert size%(1<<i)==0
        counts.append(size>>i)
        pred.append(sum((x&y).bit_count() for x,y in zip(row,labels)))
    return counts,pred,sum(y.bit_count() for y in labels)

def direct(d,H,S):
    r=isqrt(d-1)+1
    visits=0
    out=set()
    for x in range(1<<d):
        ok=x not in H or x in S
        n=0
        for i in range(d):
            pay(1);visits+=1
            y=x^(1<<i)
            ok=ok and y in H
            n+=y in S
            if n>=r or (not ok and n+d-i-1<r):break
        if ok or n>=r:out.add(x)
    return out,visits

def sparse(d,H,S):
    r=isqrt(d-1)+1
    pay(len(S)*d)
    votes=Counter(x^(1<<j) for x in S for j in range(d))
    pay(len(votes))
    out={x for x,n in votes.items() if n>=r}
    visits=len(S)*d+len(votes)
    for v in H:
        pay(1);visits+=1
        x=v^1
        if x in out or (x in H and x not in S):continue
        for j in range(1,d):
            pay(1);visits+=1
            if (x^(1<<j)) not in H:break
        else:out.add(x)
    return out,visits
def run(tag,d,receipts,width=64):
    T=1<<d
    W=min(T,width)
    maps,inputs=sectors(d,receipts,W,False)
    assert (maps,inputs)==sectors(d,receipts,W,True)
    H,S,E,Q=[fixed(row,W,T) for row in maps]
    assert S|E|Q==H
    assert len(H)==len(S)+len(E)+len(Q)
    direct_out,n=direct(d,H,S)
    other,k=sparse(d,H,S)
    assert direct_out==other
    out,cost=predicates(d,maps,W,'carry')
    ripple,a=predicates(d,maps,W,'plain')
    assert out==ripple and fixed(out,W,T)==direct_out
    c,p,y=totals(maps,out)
    assert c==[len(S),len(E)//2,len(Q)//4]
    assert p==[len(A&direct_out) for A in (S,E,Q)] and y==len(direct_out)
    if tag:
        print(tag,'d',d,'W',W,'inputs',inputs,'sizes',c,'pred',p,y,'direct',n,'sparse',k,'carry',sum(cost.values()),'ripple',sum(a.values()),'summary',8*T//W,'map',4*T//W)
    return n,k,sum(cost.values()),sum(a.values())

def random_receipts(d,rng):
    T=1<<d
    perm=rng.sample(range(d),d)
    def scatter(i):
        return sum((1<<j) for x,j in enumerate(perm) if (i>>x)&1)
    out=[]
    at=0
    while at<T:
        v=rng.choice([j for j in (1,2,4) if at%j==0 and at+j<=T])
        for _ in range(rng.randrange(4)):
            out.append((scatter(at+rng.randrange(v)),scatter(v-1)))
        at+=v
    rng.shuffle(out)
    return out

print(sys.version)
rng=Random(431219)
cases=[]
for d in range(1,8):
    for _ in range(6):
        cases.append(run('',d,random_receipts(d,rng),rng.choice([8,16,64])))
print('random',len(cases),[sum(xs) for xs in zip(*cases)],'charged',600000-left)
for name,d,receipts in [
 ('boundary',7,[(63,64),(0,65),(62,0),(127,64),(1,65),(64,65)]),
 ('dense',11,[(x,0) for x in range(2048)]),
 ('mixed',11,random_receipts(11,rng)),
 ('none',11,[]),
 ('few',11,[(63,0),(64,0),(70,1)]),
 ('pairs',11,[(x,1) for x in range(0,2048,2)]),
 ('short',3,[(1,0),(2,2)]),
 ('duplicates',8,[(x%4,3) for x in range(256)]),
]:
    run(name,d,receipts)
bad=[(0,1),(2,1),(0,2)]
print('same size alias',sectors(2,bad,4,False)[1])
for stream in [bad,[(0,1),(0,0)],[(0,1),(0,2)],[(4,0)],[(0,7)]]:
    try:sectors(2,stream,4,True)
    except ValueError:pass
    else:raise AssertionError
print('5 strict rejections. charged',600000-left)

