from fractions import Fraction as Q
from math import comb,isqrt
from sampling import score_table
if not __debug__: raise RuntimeError
for n in (64,128,256,512,1024):
    for d in sorted(set((isqrt(40*n-1),n//2,n))):
        if d<isqrt(40*n-1): continue
        scores,bias=score_table(n,d)
        print("table",n,d,"range",format(float(max(scores)-min(scores)),'.4g'),"bias",float(bias))
        for t in sorted(set([0,1,2,n//2,n-1,n])):
            raw=sum(s*comb(d,j)*t**j*(n-t)**(d-j) for j,s in enumerate(scores))/n**d
            assert bool(t)-bias<=raw<=int(bool(t))
# Direct two-block query trees on manageable exact parameters.
def model(k,l,A):
    nodes=[Q(A*j*j,k) for j in range(1,l+1)]
    assert nodes[-1]<=1
    from math import prod
    events=[(p,-prod(t/(t-p) for t in nodes if t!=p)/(k*p)) for p in nodes]
    assert all(sum(c*p**i for p,c in events)==(-Q(1,k) if i==1 else 0) for i in range(1,l+1))
    return events

def response(k,events,star,queries,answers):
    # Distinct queries within each block. A singleton may be outside the query.
    ones=sum(answers)
    if star==None: weight=Q(not ones)
    elif ones==0: weight=1-Q(queries.count(star),k)
    elif ones==1: weight=Q(int(queries[answers.index(1)]==star),k)
    else: weight=0
    for p,c in events:
        mass=2*abs(c)
        for block in range(2):
            tape=[x for q,x in zip(queries,answers) if q==block]
            active=Q(c>0) if block==star else Q(1,2)
            mass*=active*p**sum(tape)*(1-p)**tape.count(0)+(1-active)*(not any(tape))
        weight+=mass
    return weight/(1+2*sum(abs(c) for p,c in events))

from itertools import product
for l in range(1,6):
    d=8
    A=128
    k=100000*l*l
    events=model(k,l,A)
    cap=sum(comb(d,i)*(2*events[-1][0])**i for i in range(l+1,d+1))
    policies=[lambda a:0,lambda a:len(a)%2,lambda a:sum(a)%2,lambda a:int(not any(a))]
    largest=0
    for choose in policies:
        laws=[]
        for star in [None,0,1]:
            law=[]
            for a in product(range(2),repeat=d):
                q=[choose(a[:i]) for i in range(d)]
                law.append(response(k,events,star,q,a))
            assert sum(law)==1
            laws.append(law)
        for row in laws[1:]:
            tv=sum(abs(x-y) for x,y in zip(laws[0],row))/2
            assert tv<=cap
            largest=max(largest,tv)
    print("tree",l,"max tv",format(float(largest),'.5g'),"bound",format(float(cap),'.5g'))
