from math import prod,comb
from fractions import Fraction as Q
from itertools import combinations, product
used=0
def reserve(n):
    global used
    assert used+n<=1700000
    used+=n

for k,d in [(2,1),(2,2),(3,1),(3,2)]:
    C=list(product(range(k),repeat=d))
    c=len(C)
    m=c+4*d*k
    def edges(a,b):
        l,i=divmod(a,m)
        r,j=divmod(b,m)
        if l!=r or a==b:return False
        i,j=sorted((i,j))
        if j<c:return True
        s,y=divmod(j-c,4*d)
        if i<c:return y<d and C[i][y]==s
        return (i-c)//(4*d)==s
    reserve(m*m)
    N=[sum(1<<j for j in range(m) if edges(i,j)) for i in range(m)]+[0]
    vc=0
    if m<=20:
        for b in range(1,(m+1).bit_length()):
            reserve(comb(m,b))
            for B in combinations(range(m),b):
                z=sum(1<<i for i in B)
                if len({v&z for v in N})==1<<b:
                    vc=b
                    break
        assert vc<=8*d
    trials=[(tuple(range(d)),Q(1,2)),(tuple(range(d)),Q(1,4096))]
    if k==d==2:trials.append(((0,0),Q(1,4096)))
    for h,delta in trials:
        # Same secret in each block. All balanced choices are equivalent here.
        reserve(comb(m*k,k))
        u=Q(1,16*k*d)
        markers=[(g,tuple(range(g*m+c+a*4*d,g*m+c+(a+1)*4*d))) for g in range(k) for a in range(k)]
        hidden=tuple(g*m+C.index(h) for g in range(k))
        odds={v:u*(1-delta*edges(v,hidden[g])) for g,B in markers for v in B}
        den=prod(1+w for w in odds.values())
        z=prod(1+sum(odds[v] for v in B) for g,B in markers)/den
        def risk(U):
            # For lower completion, omitted markers are integrated out.
            # For upper completion, any pair inside U already gives an edge.
            um=set(U)&odds.keys()
            low=z if not um else (prod(1+sum(odds[v] for v in B if v not in um) for g,B in markers)*
                     prod(1+odds[v] for v in um)/den)
            if any(edges(a,b) for a,b in combinations(U,2)):return low
            top=prod(1+sum(odds[v] for v in B if not any(edges(v,i) for i in U)) for g,B in markers)/den
            return low-top
        best=risk(hidden)
        bad=0
        for U in combinations(range(k*m),k):
            if U==hidden: continue
            if any(edges(a,b) for a,b in combinations(U,2)):
                assert z-best>Q(1,2)
                continue
            t=k*d-sum(sum(x==y for x,y in zip(C[i%m],h)) for i in U if i%m<c)
            gap=risk(U)-best
            if gap<0:bad+=1
            if len(set(h))==d:assert gap>=t*delta/(128*k*d)
        assert (bad>0)==(len(set(h))<d)
        print(k,d,"vc",vc or "skipped",h,delta,"better omissions",bad)
print("units",used)

