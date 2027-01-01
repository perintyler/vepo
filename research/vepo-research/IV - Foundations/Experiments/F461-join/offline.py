from itertools import product
from functools import cache
units=0
def charge():
    global units
    assert units+1<=750000
    units+=1
@cache
def shapes(n):
    if n==1:return [()]
    out=[]
    for i in range(0,(n-1)//2+1):
        j=n-1-i
        for a in shapes(i) if i else [None]:
            for b in shapes(j):
                if i==j and a>b:continue
                charge()
                out.append((a,b) if a is not None else (b,))
    return out

@cache
def zero(t):
    charge()
    (a,b),(c,d)=[zero(u) for u in t]+[(1,1)]*(2-len(t))
    return b*d,a*d+b*c
for n in range(2,17):
    q,r=divmod(n,3)
    values=[(a+2*b,t) for t in shapes(n-1) for a,b in [zero(t)]]
    w,t=min(values)
    print(n,w,4**q*(2,3,5)[r],str(t).replace('()','x').replace(',)',')'))

# Minimal points for each residue in (total, sum with two private choices).
gen={i:set() for i in range(3)}
gen[0].add((1,1))
for step in range(7):
    new={i:s.copy() for i,s in gen.items()}
    for i,j in product(range(3),repeat=2):
        q,r=divmod(i+j+1,3)
        for (a,b),(c,d) in product(gen[i],gen[j]):
            charge()
            new[r].add((b*d/4**q,(a*d+b*c)/4**q))
    for i in range(3):
        best=float("inf")
        gen[i]=set()
        for x,y,a,b in sorted((a+b,a+2*b,a,b) for a,b in new[i]):
            charge()
            if y<best:
                best=y
                gen[i].add((a,b))
    print(step,[len(s) for s in gen.values()],[sorted(s)[:5] for s in gen.values()])
print('charged incl replay',2*units)
