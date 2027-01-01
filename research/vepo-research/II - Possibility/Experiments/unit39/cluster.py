from itertools import combinations,product
from collections import Counter
from random import Random
work=sets=0
def charge(q=1):
    global work
    work+=q
    if work>4000000: raise OverflowError('work')
def probe(q=1):
    global sets
    sets+=q
    if sets>1000000: raise OverflowError('subsets')

def layout(n,edges):
    ruler=[0]
    while len(ruler)<n:
        diffs={j-i for i,j in combinations(ruler,2)}
        x=ruler[-1]+1
        while any(x-j in diffs for j in ruler): x+=1
        ruler.append(x)
    T=4*(ruler[-1]+1)
    h=n+2
    t=[h*(4*T+x) for x in ruler]
    R=10*h*T
    assert len({y-x for x,y in combinations(t,2)})==n*(n-1)//2
    allowed={R,*t,*(R-x for x in t)}
    allowed.update(t[j]-t[i] for i,j in combinations(range(n),2) if (i,j) not in edges)
    interior={x for x in allowed if R-x in allowed}
    assert interior==set(t)|{R-x for x in t}
    assert all((R-x-y) not in allowed for x in t for y in t)
    return R,h,allowed

def coefficients(R,allowed):
    counts=Counter()
    def visit(k,s,nexts):
        probe()
        counts[k]+=(R-s+1)<<(R-s)
        charge(1+len(nexts))
        for i,x in enumerate(nexts):
            charge(len(nexts)-i)
            visit(k+1,x,[y for y in nexts[i+1:] if y-x in allowed])
    visit(1,0,sorted(allowed))
    return counts

def signed(counts,D):
    z=0
    for k,v in counts.items():
        charge()
        z+=(-1)**(k+1)*(v<<((max(counts)-k)*D))
    return z

def verify(n,edges):
    R,h,allowed=layout(n,edges)
    D=2*R+2
    counts=coefficients(R,allowed)
    assert max(counts.values()).bit_length()<=D
    # Drop empty least-significant blocks instead of allocating zero padding.
    assert max(counts)*D+1<=2000000
    z=signed(counts,D)
    uncovered=[0]*(n+1)
    for j in range(max(counts),0,-1):
        k=(-1)**(j+1)
        a=(k*z)% (1<<D)
        assert counts[j]==a
        z=(z-k*a)>>D
        low=a%(1<<h)
        if j==2: assert low==1
        if j>=3:
            assert low%2==0 and (j<=n+2 or low==0)
            if j<=n+2: uncovered[j-2]=low//2
    assert z==0
    actual=[0]*(n+1)
    for mask in range(1,1<<n):
        probe()
        if all(not ((mask>>i)&(mask>>j)&1) for i,j in edges): actual[mask.bit_count()]+=1
    assert actual==uncovered
    return R,max(counts),sum(actual)+1

if __name__=='__main__':
    rng=Random(3901)
    total=0
    for n in range(1,5):
        pairs=list(combinations(range(n),2))
        for s in range(1<<len(pairs)):
            verify(n,{p for j,p in enumerate(pairs) if s>>j&1})
            total+=1
    print('small',total,sets,work)
    for n in range(5,11):
        for degree in (0,2,4):
            edges={(i,j) for i,j in combinations(range(n),2) if rng.randrange(4)<degree}
            print(n,len(edges),verify(n,edges))
    print('totals',sets,work)
