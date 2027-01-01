from collections import Counter,defaultdict
from itertools import combinations,permutations,product
from math import comb
from edit_index import EditIndex,ReadPlan,Unavailable
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def cycle(n):
    return {tuple(sorted((i,(i+1)%n))) for i in range(n)}

def det(n,D,E):
    result=[0]*(n+1)
    for p in permutations(range(n)):
        charge(n)
        if any(i!=v and tuple(sorted((i,v))) not in E for i,v in enumerate(p)): continue
        f=sum(i==v for i,v in enumerate(p))
        sign=(-1)**(n-f+sum(p[i]>p[j] for i,j in combinations(range(n),2)))
        for j in range(f+1):
            result[n-f+j]+=sign*comb(f,j)*D**j
    return result

def audit(n,D,E):
    options=[]
    for x in range(n):
        shared=[e for e in sorted(E) if x in e]
        options.append([None]+shared+[(x,n+i) for i in range(D-len(shared))])
    counts=Counter()
    obs=Counter()
    for choices in product(*options):
        charge(n+2)
        S=tuple(x for x,e in enumerate(choices) if e is not None)
        labels=frozenset(choices[x] for x in S)
        if len(S)!=len(labels): continue
        counts[len(S)]+=1
        obs[S,labels]+=1
    unique=[0]*(n+1)
    hist=Counter()
    for (S,labels),r in obs.items():
        charge(1)
        assert r.bit_count()==1
        hist[r]+=1
        if r==1: unique[len(S)]+=1
    assert det(n,D,E)==unique
    print(n,D,len(E),list(counts[i] for i in range(n+1)),unique,sorted(hist.items()))
audit(3,2,cycle(3))
audit(4,3,cycle(4))
audit(4,3,set(combinations(range(4),2)))
audit(6,2,cycle(3)|{(a+3,b+3) for a,b in cycle(3)})
audit(6,3,cycle(6)|{(0,3)})

sites=[g*3+j for g in (0,1,6,7) for j in range(3)]
allstates=Counter()
waves=Counter()
for mask in range(1<<12):
    charge(70)
    idx=EditIndex(10)
    for i,s in enumerate(sites):
        if mask>>i&1: idx.transition(s,now_changed=True)
    first=idx.first_batch()
    if sum(bool(v) for v in first)!=4: continue
    plan=ReadPlan(first)
    assert len(plan.addresses)==8
    second=idx.second_batch(plan)
    obs=(first,second)
    allstates[obs]+=1
    if mask.bit_count()==4 and sum(second)==4:
        waves[obs]+=1
        try: idx.recover()
        except Unavailable as exc: assert 'cycle' in str(exc)
        else: raise AssertionError
print('full waves',waves.total(),'wave vs unrestricted',sorted(Counter((r,allstates[o]) for o,r in waves.items()).items()))
assert waves.total()==47 and sum(r==1 for r in waves.values())==45
assert all(allstates[o]==2 for o in waves)
print('charged incl replay',units*2)
