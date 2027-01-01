from math import comb as C
from fractions import Fraction as Q
from itertools import product
used=0
def reserve(n):
    global used
    assert used+n<=180000
    used+=n

def modes(m,policy):
    if policy=='pair': return [(1,0,'none')]
    beta=Q(4,m)
    if policy=='simple': return [(beta,0,'none'),(1-beta,m-1,'none')]
    if m==5:
        return [(beta,0,'none'),(1-beta,1,'all')]
    gamma=2*beta/(m-2)
    lam=Q(m-4,3*(m-2)) if policy=='exact' else 0
    if not lam: gamma=beta/(m-3)
    return [((1-lam)*beta,0,'none'),(lam*beta,2,'except'),
            (gamma,2,'all'),(1-beta-gamma,m-1,'none')]

def saving(m,p):
    beta=Q(4,m)
    return {'pair':4*m-2,'simple':3*m+3-beta,
            'fill':3*m+3 if m>=6 else 3*m+2+beta,
            'exact':3*m+3+beta*Q(m-4,3*(m-2)) if m>=6 else 3*m+2+beta}[p]

def conditional(m,p,a,b):
    regular=Q(m-b,m)*(Q(2,m-1) if a==1 and b else Q(2,m) if a==2 else 0)
    beta=Q(4,m)
    f=0
    if b>=2:
        if p=='pair': f=1
        elif p=='simple' or b==m: f=beta
        elif m==5: f=1
        elif b==m-1: f=Q(4,b)
        elif p=='exact': f=Q(4,m-2)
        else: f=beta+beta/(m-3)
    return regular+Q(b,m)*f*(1 if a==0 else Q(1,m) if a==1 else 0)

def profiles(m,p):
    # Symmetry: fix A0,B0 swapped, audits B1..Bs and guessed missing B(s+1).
    N=1<<m
    first=(N-2)|N
    full=N*N-1
    second=full^first
    alpha=Q(2*m,(m-1)**2)
    risks=[[Q(0)]*(m+1) for _ in range(m+1)]
    savings=0
    for prob,s,guess in modes(m,p):
        if not prob: continue
        reserve(2*N*N)
        for coin,weight in [(True,alpha),(False,1-alpha)]:
            for world in range(N*N):
                r=world&first
                query=second
                if r==N:
                    query=1|(((1<<(s+1))-2)*N)
                elif r.bit_count()==1:
                    query=0 if coin else second^1
                seen=world&query
                output=r|seen
                if r==N and seen//N and guess!='none':
                    output|=second^query
                    if guess=='except' and (seen//N).bit_count()==2:
                        output^=N<<(s+1)
                if world.bit_count()<=1:
                    assert output==world
                    savings+=weight*prob*(m-query.bit_count())
                if output!=world:
                    a=(world%N).bit_count()
                    b=(world//N).bit_count()
                    risks[a][b]+=weight*prob
    assert savings==saving(m,p),(m,p,savings)
    return [[risks[a][b]/C(m,a)/C(m,b) for b in range(m+1)] for a in range(m+1)]

def dual(m):
    # For each observed sample with j missing, choose i further missing by name.
    # A specific named guess is correct on exactly one completion. Other outputs
    # are dominated, identical sample count classes can minimize separately.
    c=Q(m-3,C(m-1,2))
    for s in range(m):
        d=m-1-s
        choices=[([d] if j==s else range(min(d,2-j)+1)) for j in range(min(2,s)+1)]
        reserve(6)
        for guesses in product(*choices):
            e=[C(m-1,i) for i in range(3)]
            for j,i in enumerate(guesses):
                if i+j<=2: e[i+j]-=C(s,j)
            if m==5: assert d<=3+e[0]
            assert 3*d<=2*sum(e[:2])+c*e[2],(m,d,e)

for m in range(5,36):
    dual(m)
    for p in ('pair','simple','fill','exact'):
        if p=='fill' and m==5: continue
        menu=modes(m,p)
        assert min(x[0] for x in menu)>=0 and sum(x[0] for x in menu)==1
        assert 3*m-1+sum(w*(m-1-s) for w,s,_ in menu)==saving(m,p)
        table=profiles(m,p) if m<=6 else None
        reserve((m+1)**2)
        worst=0
        for a,b in product(range(m+1),repeat=2):
            risk=(conditional(m,p,a,b)+conditional(m,p,b,a))/2
            if table is not None:
                assert table[a][b]==conditional(m,p,a,b),(m,p,a,b,table[a][b],conditional(m,p,a,b))
            if p!='pair' or a+b<=2: assert risk<=Q(2,m),(m,p,a,b,risk)
            if a+b<=1: assert not risk
            worst=max(worst,risk)
        assert worst==(Q(1,2) if p=='pair' else Q(2,m))
        if m in (5,6,7,20,35): print(m,p,saving(m,p),worst)
print('charged',used)

