from itertools import product,combinations
from chains import frontier

def subsets(seq):
    for mask in range(1<<len(seq)):
        yield {v for i,v in enumerate(seq) if mask>>i&1}

def below(d):
    return {(i,j) for j,v in enumerate(d) for i in range(j) if v>>i&1}

def width2(e,n):
    return all(not e.isdisjoint(combinations(triple,2)) for triple in combinations(range(n),3))

def transitive(e):
    return all((a,d) in e for a,b in e for c,d in e if c==b)

count=checks=cases=0
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for cuts in product((0,1),repeat=n-1):
        if n==5 and 0 in cuts:continue
        t=[sum(cuts[:i]) for i in range(n)]
        if any(t.count(x)>2 for x in t):continue
        available=[(i,j) for i,j in pairs if t[i]<t[j]]
        orders=[e for e in subsets(available) if transitive(e) and width2(e,n)]
        for orig in subsets(available):
            count+=1
            opt={len(pairs)-len(e) for e in orders if orig<=e}
            cases+=len(orders)
            z=frontier(t,orig)
            assert z.exact and opt==set(range(z.ties,z.best+1))
            for q in opt:
                checks+=1
                e=below(z.at(q))
                assert orig<=e and e in orders and len(e)==len(pairs)-q
                assert sum(all(b not in s or a in s for a,b in e) for s in subsets(range(n)))==1+n+q
print(count,checks,cases)
