from bridge import *
from candidates import corpus
from math import prod
def classify(U,A,B,ignore=False):
    c={}
    for i in bits(U):
        v=sum(1<<j for j,(x,w) in enumerate(A+B) if x&i)
        if v or not ignore:c[v]=c.get(v,0)|i
    return list(c.values())

def solve(U,A,B,w,ignore=False):
    c=classify(U,A,B,ignore)
    k=len(c)
    q=1<<k
    # zeta tables for A contained in the complement and B in the processed classes
    charge(w,'states',q,1000000)
    charge(w,'updates',2*q*k)
    arrays=[[0]*q for _ in [0,1]]
    for bag,tab in zip([A,B],arrays):
        for x,v in bag:
            idx=sum(1<<j for j,C in enumerate(c) if x&C)
            assert x and idx
            tab[idx]+=v
        for j in bits(q-1):
            for y in range(q):
                if y&j:tab[y]+=tab[y^j]
    a,b=arrays
    def arc(y,j):
        t=c[j.bit_length()-1].bit_count()
        cost=a[-1]-a[(q-1)^y]-b[y]
        mid=cost+b[y]-b[y^j] if t>1 else cost
        return mid,(t-1)*mid+cost
    p=[0]*q
    for y in range(1,q):p[y]=min(max(p[y^j],arc(y,j)[0]) for j in bits(y))
    T=p[-1]
    opt=[0]+[inf]*(q-1)
    for y in range(1,q):
        if p[y]>T:continue
        for j in bits(y):
            peak,v=arc(y,j)
            if peak<=T:opt[y]=min(opt[y],opt[y^j]+v)
    x=q-1
    order=[]
    while x:
        j=next(j for j in bits(x) if arc(x,j)[0]<=T and opt[x]==opt[x^j]+arc(x,j)[1])
        order.append(c[j.bit_length()-1])
        x^=j
    seq=list(bits(U^sum(c)))+[j for block in order[::-1] for j in bits(block)]
    vals=[score(x,A,B) for x in accumulate(seq,or_,initial=0)]
    assert (max(vals),sum(vals))==(T,opt[-1])
    return T,opt[-1]
def inputs():
    for tag,f,_ in corpus():
        pairs=Counter((a,b) for a,b in zip(f.a,f.b) if (a|b).bit_count()>1)
        pick=sorted(pairs,key=lambda row:(-pairs[row],row))[:6]
        def agg(rows):
            a,b=Counter(),Counter()
            for x,y in rows:a[x]+=pairs[x,y];b[y]+=pairs[x,y]
            return list(a.items()),list(b.items())
        yield tag,f,agg(pick),agg(pairs)
def real():
    target={s.split()[0]:tuple(map(int,s.split(')')[1].split()[:2])) for s in (Path(__file__).parent.parent/'bridges153'/'second.log').read_text().splitlines()}
    for tag,f,small,full in inputs():
        w=Counter()
        k,m=[len(classify(f.U,*t,True)) for t in (small,full)]
        v=solve(f.U,*small,w,True)
        assert v==target[tag]
        y=solve(f.U,*full,Counter(),True) if m<=18 else None
        print(tag,f.n,k,v,m,y,dict(w),flush=True)
def random():
    rng=Random(15401)
    totals=Counter()
    for n in range(2,9):
        for _ in range(10):
            masks=[rng.randint(1,(1<<rng.randrange(1,5))-1) for j in range(n)]
            A,B=[[(sum(1<<i for i,x in enumerate(masks) if x&b),rng.randrange(1,10)) for b in bits(15) if any(m&b for m in masks) and rng.randrange(2)] for i in (0,1)]
            U=(1<<n)-1
            z=solve(U,A,B,totals)
            c=[score(x,A,B) for x in range(1<<n)]
            best=(inf,inf)
            count=0
            for p in permutations(bits(U)):
                path=[c[x] for x in accumulate(p,or_,initial=0)]
                best=min(best,(max(path),sum(path)))
                count+=1
            assert z==best
            totals['perms']+=count
            totals['collapsed']+=int(len(classify(U,A,B))<n)
    print('controls',totals)
from pathlib import Path
if __name__=='__main__':random();real()
