from fractions import Fraction as Q
from math import comb, prod
from collections import defaultdict

n,z,r = 24,12,3
jobs = [(d,L,far) for d,L in ((2,3),(3,3),(4,3),(5,2)) for far in (True,False)]
reserve = 8000
for d,L,far in jobs:
    T = d*L//2
    reserve += d*r*(n+1) + comb(T-1+2*d,T-1)*(d*r+2*d)
print('reserve',reserve)
assert reserve <= 175000

def run(d,L,far):
    law = []
    for k in range(r):
        marginals = []
        for i in range(d):
            b = ((i+k)%3==0)
            marginals.append([comb(n,j)**2*(100**(j if b else n-j) if far else 1)
                              for j in range(n+1)])
        law.append(marginals)
    modes = [[m.index(max(m)) for m in w] for w in law]
    D = min(sum(abs(z-a) for a in m) for m in modes)
    T = d*L//2
    states = {(L,)*(2*d):1}
    answer = 0
    for t in range(T):
        assert sum(states.values())==(2*d)**t
        nxt = defaultdict(int)
        total = 0
        exhausted = 0
        for u,mult in states.items():
            denom,face = 0,0
            for k,w in enumerate(law):
                parts = [row[z-u[2*i]:z+1+u[2*i+1]] for i,row in enumerate(w)]
                counts = list(map(sum,parts))
                a = prod(counts)
                mass = sum((row[0]+row[-1])*(a//b) for row,b in zip(parts,counts))
                loss = sum(((0 if u[2*i] else row[0])+(0 if u[2*i+1] else row[-1]))*(a//b)
                           for i,(row,b) in enumerate(zip(parts,counts)))
                assert 2*n*mass >= a*(D-d*L)
                assert loss<=a*u.count(0)
                denom += a
                face += mass-loss
            total += mult*Q(face,denom)
            exhausted += u.count(0)*mult
            for i in range(2*d):
                v = list(u)
                v[i] = max(0,v[i]-1)
                nxt[tuple(v)] += mult
        prob = Q(sum(comb(t,j)*(2*d-1)**(t-j) for j in range(L,t+1)),(2*d)**t)
        assert exhausted == prob*(2*d)**(t+1)
        mean = total/(2*d)**(t+1)
        assert mean >= Q(D-d*L,4*n*d)-prob
        answer += mean
        states = nxt
    print(d,L,far,D,T,len(states),round(float(answer),6))

for job in jobs:
    run(*job)
