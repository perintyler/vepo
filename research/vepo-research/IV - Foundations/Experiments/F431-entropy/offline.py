from collections import Counter
from itertools import combinations
from math import factorial,log2
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def enumerate_groups(d,s):
    charge(1)
    if not s:
        yield ()
        return
    for a in combinations(s[1:],d-1):
        for tail in enumerate_groups(d,tuple(x for x in s[1:] if x not in a)):
            yield ((s[0],*a),)+tail

def observe(ids,groups):
    obs=[0]*len(ids)
    for g in groups:
        charge(len(g)**2)
        for x,y in combinations(g,2):
            bit=1<<((ids[x]^ids[y]).bit_length()-1)
            obs[x]|=bit
            obs[y]|=bit
    return tuple(obs)

for d,m in [(2,2),(2,3),(2,4),(2,5),(3,2),(3,3),(3,4),(4,2),(5,2),(6,2)]:
    n=d*m
    table=Counter()
    comb=set()
    for g in enumerate_groups(d,tuple(range(n))):
        table[observe(range(n),g)]+=1
        if d==2: comb.add(observe([1<<x for x in range(n)],g))
    total=table.total()
    assert total==factorial(n)//(factorial(d)**m*factorial(m))
    largest=max(table.values())
    limit=factorial(m)**(d-1)
    assert largest<=limit and (largest==limit)==(m&(m-1)==0)
    charge(len(table))
    entropy=sum(k*log2(total/k) for k in table.values())/total
    low=log2(total/largest)
    assert low>=n*log2(1.5)/9-1e-10
    if d==2: assert len(comb)==total
    print(d,m,total,largest,limit,round(low/n,5),round(entropy/n,5),len(comb))
print('charged incl replay',2*units)
