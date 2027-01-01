from itertools import permutations, combinations, product
from math import factorial, comb
import sys
left=350000
def pay(n):
    global left
    if n>left:raise RuntimeError('cap')
    left-=n

def mask(p):
    pay(1)
    return sum(1<<(x*6+y) for x,y in combinations(p,2) if x>y)
def subset(s):
    pay(1)
    return sum(1<<(y*6+x) for x,y in combinations(s,2))
def inv(p):
    return mask(p).bit_count()

def clip(p):
    n=len(p)
    box=set()
    for v in product(range(2),repeat=n):
        pay(1)
        first=next((x for x in range(n) if v[x]),n)
        pivot=next((x for x in p if v[x]),n)
        box.add((pivot,first))
    count=1
    zeros=set()
    for pivot in p:
        pay(1)
        possible=set(range(pivot+1))-zeros
        assert possible=={x for r,x in box if r==pivot}
        count+=len(possible)
        zeros.add(pivot)
    assert count==len(box)==n+1+inv(p)
    return count
print(sys.version)
for n in range(1,6):
    values=[clip(p) for p in permutations(range(n))]
    print('clipped',n,len(values),min(values),max(values),'unrestricted',n+1)

rates=[(0,1),(1,4),(1,3),(2,5),(1,2)]
for n in range(2,7):
    subsets=[(subset(s),k) for k in range(2,n+1) for s in combinations(range(n),k)]
    numbers=[0]*len(rates)
    global_counts=numbers.copy()
    for p in permutations(range(n)):
        sig=mask(p)
        pay(len(subsets))
        costs=[((sig&v).bit_count(),k+1) for v,k in subsets]
        for j,(a,b) in enumerate(rates):
            pay(1)
            numbers[j]+=all(d*b<=a*c for d,c in costs)
            global_counts[j]+=sig.bit_count()*b<=a*(n+1)
    # Fibonacci counts plus one adjacent length-three block with two possible orders
    fib=[1,1]
    for k in range(2,n+1):fib.append(fib[-1]+fib[-2])
    closed=fib[n]+2*sum(fib[i]*fib[n-i-3] for i in range(n-2))
    assert numbers[-1]==closed
    print('center',n,numbers,'global',global_counts)
print('charges',350000-left)

