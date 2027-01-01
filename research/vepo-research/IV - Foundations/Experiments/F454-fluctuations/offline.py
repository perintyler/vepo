from itertools import product,combinations
from collections import defaultdict,Counter
from math import comb
from fractions import Fraction as F
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
edges=list(combinations(range(4),2))
classes=defaultdict(list)
for x in product(range(5),repeat=6):
    charge(6)
    s=[0]*4
    code=[]
    for v,(i,j) in zip(x,edges):
        if v:
            a,b=divmod(v-1,2)
            s[i]+=a
            s[j]+=b
            code.append(a^b)
        else:
            code.append(-1)
    classes[tuple(code),tuple(s)].append(x)

dist=Counter()
for (code,s),rows in classes.items():
    charge(6*len(rows))
    v=list(range(4))
    b=0
    for l,(x,y) in enumerate(edges):
        if any(r[l]!=rows[0][l] for r in rows):
            a,c=v[x],v[y]
            if a==c: b+=1
            else: v=[a if u==c else u for u in v]
    low=(len(rows)-1).bit_length()
    size=0
    while True:
        found=False
        for ix in combinations(range(6),size):
            charge(len(rows))
            if len({tuple(r[z] for z in ix) for r in rows})==len(rows):
                found=True
                break
        if found: break
        size+=1
    assert low<=size<=b
    e=6-code.count(-1)
    dist[low,size,b]+=len(rows)*F(1,8)**e*F(1,2)**(6-e)
assert sum(dist.values())==1
for k,p in sorted(dist.items()): print(k,str(p))
print('finite c=2 p=.5 n=4')
for Q in range(4):
    a=sum(p for (l,s,b),p in dist.items() if b<=Q)
    z=sum(p for (l,s,b),p in dist.items() if s<=Q)
    u=sum(p*min(F(1),F(2**(Q+1),2**l)) for (l,s,b),p in dist.items())
    assert a<=z<=u
    print(Q,float(a),float(z),float(u))
print('charged incl replay',units*2)
