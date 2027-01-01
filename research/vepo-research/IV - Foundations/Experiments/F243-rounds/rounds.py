from itertools import combinations,permutations
from collections import Counter
from math import ceil
cost=0
def tick():
    global cost
    assert cost<600000
    cost+=1

def observe(rows,z):
    hits=set()
    visits=0
    tested=set()
    for row in rows:
        for x in row:
            visits+=1
            tested.add(x)
            if x in z:
                hits.add(x)
                break
    return hits,visits,tested

n=6
orders=list(permutations(range(n)))
pairs=list(combinations(range(n),2))
table=[[observe([w],z) for z in pairs] for w in orders]
counts=Counter()
for a,b in combinations(range(1,len(orders)),2):
    tick()
    # Hidden cardinality here is two for the blocker audit
    price=0
    residual=0
    for u,v,w in zip(table[0],table[a],table[b]):
        price=max(price,u[1]+v[1]+w[1])
        residual=max(residual,n-len(u[2]|v[2]|w[2]))
    counts[residual,price]+=1
print('pair residual and price',sorted(counts.items()))

def lex(rows,z):
    if not z:return []
    k=len(rows)
    if k<=z:return [[x] for x in rows]
    if z==1:return [rows]
    if z==2:return [rows,rows[::-1]]
    # All bit preferences suffice for these small terminal blocks
    return [[rows[i] for i in sorted(range(k),key=lambda i:i^u)] for u in range(k)]
def scenario(n,z,t):
    blocks=[list(range(i,n,t)) for i in range(t)]
    worst=used=0
    for hidden in combinations(range(n),z):
        tick()
        seen,paid,known=observe(blocks,hidden)
        suffixes=[list(x for x in row if x not in known) for row in blocks]
        remaining=z-len(seen)
        rows=[w for row in suffixes if row for w in lex(row,remaining)]
        got,more,_=observe(rows,hidden)
        assert got|seen==set(hidden)
        worst=max(worst,paid+more)
        used=max(used,len(rows)+t)
        # Alternative synchronized peeling with two ends
        active=list(range(n))
        recovered=set()
        rounds=copies=work=0
        while len(recovered)<z:
            rows=[active]
            if len(recovered)+1<z:rows.append(active[::-1])
            got,price,tested=observe(rows,hidden)
            assert len(got)==len(rows)
            recovered|=got
            active=[v for v in active if v not in tested]
            rounds+=1
            copies+=len(rows)
            work+=price
        assert rounds==ceil(z/2) and copies==z and work<=n
    print('n z blocks max copies max visits',n,z,t,used,worst)

for n,z in [(16,3),(16,5),(24,5),(24,6)]:
    for t in (2,5) if z!=6 else (5,):
        scenario(n,z,t)
print('checks',cost)
