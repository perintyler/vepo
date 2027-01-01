from fractions import Fraction as Q
from itertools import product,combinations,combinations_with_replacement
from math import prod,comb
from moments import coefficients,recommend,burst_model

if not __debug__: raise RuntimeError
checks=0
for k in range(1,31):
    for d in range(1,k+1):
        gamma,co=coefficients(k,d)
        for i in range(k+1):
            g=sum(w*comb(i,j) for j,w in enumerate(co,1))
            assert gamma*bool(i)<=g<=int(i>0)
            checks+=1
        bursts=burst_model(k,d)
        for s in range(1,d+1):
            assert sum(c*p**s for p,c in bursts)==(-Q(1,k) if s==1 else 0)
            checks+=1
        assert sum(abs(c) for p,c in bursts)<=Q(4*d*d,k)
print("polynomial checks",checks)

def outcome(k,bursts,star,positions,pattern):
    mass=Q(0)
    for index in range(k):
        if tuple(int(star*k+index==i) for i in positions)==pattern:
            mass+=Q(1,k)
    for p,c in bursts:
        term=2*abs(c)
        for g in {i//k for i in positions}:
            row=[x for i,x in zip(positions,pattern) if i//k==g]
            active=Q(1,2) if g!=star else Q(c>0)
            term*=active*p**sum(row)*(1-p)**row.count(0)+(1-active)*(not any(row))
        mass+=term
    return mass/(1+2*sum(abs(c) for _,c in bursts))
tests=0
for k,d,M in ((4,2,3),(5,3,3),(4,4,2)):
    bursts=burst_model(k,d)
    for size in range(1,d+1):
        for positions in combinations(range(k*M),size):
            total=0
            for pattern in product((0,1),repeat=size):
                vals={outcome(k,bursts,s,positions,pattern) for s in range(M)}
                assert len(vals)==1
                total+=vals.pop()
                tests+=1
            assert total==1
    def prob(t):
        return outcome(k,bursts,0,t,(1,)*len(t))
    team,lo,hi,alpha=recommend(k*M,k,d,prob)
    for s in range(M):
        actual=1-outcome(k,bursts,s,team,(0,)*k)
        assert lo<=actual<=hi
    print("case",k,d,M,"selected",team,"cert",lo,hi,alpha)
print("patterns",tests)

for k,d,M in ((8,1,4),(16,2,4),(24,3,4)):
    bursts=burst_model(k,d)
    Z=1+2*sum(abs(c) for p,c in bursts)
    def hit(team,s):
        return 1-outcome(k,bursts,s,team,(0,)*k)
    best=mixed=0
    for sizes in combinations_with_replacement(range(k+1),M):
        if sum(sizes)!=k: continue
        team=tuple(j*k+i for j,x in enumerate(sizes) for i in range(x))
        score=[hit(team,s) for s in range(M)]
        best=max(best,max(score))
        mixed=max(mixed,sum(score)/M)
    assert mixed/best<=Q(1,M)+Z-1
    print("mixed",k,d,M,"optimal hidden ratio",float(mixed/best),"cert",float(coefficients(k,d)[0]))
for d in (1,2,4,8,16,32):
    k=4096
    alpha=coefficients(k,d)[0]
    impossible=min(1,Q(1,k)+2*sum(abs(c) for p,c in burst_model(k,d)))
    print("panel",k,d,round(float(alpha),6),round(float(impossible),6))
