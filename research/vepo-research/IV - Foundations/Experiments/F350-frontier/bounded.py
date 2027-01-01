from itertools import product, permutations
from math import factorial
used=0
assert sum(n**(n-2)*n*(n+1)//2 for n in range(2,7))+sum(n**n*factorial(n) for n in range(2,6))==410586
def charge(q):
    global used
    assert used+q<=420000
    used+=q
for n in range(2,7):
    base=set(range(n))
    tight=0
    for word in product(range(n),repeat=n-2):
        left=base.copy()
        edges=set()
        charge(n*(n+1)//2)
        for s,i in enumerate(word+(n-1,)):
            v=min(left-set(word[s:]))
            edges.add(tuple(sorted((i,v))))
            left.remove(v)
        j=min(v for i,v in edges if i==0)
        missing=[(x,y) for x in base for y in base if x<y and (x,y) not in edges]
        if not any(x==0 for x,y in missing):
            assert all((0,v) in edges for v in range(1,n))
            continue
        tight+=1
        # Extra loss on singleton 0 is 1/2. All other potentially harmful rows are absent edges.
        assert max(sum(i in e for i in (0,j)) for e in missing)<=1
        witness=next(e for e in missing if e[0]==0)
        assert min(int(i!=0)+int(i in witness) for i in base)==1
    assert tight==n**(n-2)-1
    print("star",n,tight,used)
for n in range(2,6):
    sims=list(permutations(range(n)))
    for prediction in product(range(n),repeat=n):
        charge(len(sims))
        successes=sum(sum(x==y for x,y in zip(p,prediction)) for p in sims)
        assert successes==factorial(n)
    print("permutations",n,used)
print("units",used)
