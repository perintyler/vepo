from itertools import combinations
from collections import Counter
units=40000+sum((1<<e)*n+29*(1<<n)*n+121*(e+200) for n,e in [(6,11),(7,12),(8,14)])+501*49
assert units<=750000
def split(m):
    candidates=[]
    for a in range(7):
        for b in range(7):
            if 6*a+8*b<=m:
                t,u=divmod(m-6*a-8*b,7)
                candidates.append((u,11*a+14*b+12*t+3*u,a,b,t))
    return min(candidates)
waves={
  6:[[ (1,4),(3,5)],[(0,3),(1,5),(2,4)],[(0,4),(1,3),(2,5)],[(0,5),(1,2),(3,4)]],
  7:[[(i,3+(i+j)%4) for i in range(3)] for j in range(4)],
  8:[[(i,4+(i+j)%4) for i in range(4)] for j in (1,2,3)]+[[(4,5),(6,7)]]
}
for n,w in waves.items():
    for batch in w:assert len(set().union(*batch))==2*len(batch)
    E=sum(w,[])
    assert len(set(E))==len(E)
    inc=[sum(1<<j for j,e in enumerate(E) if i in e) for i in range(n)]
    errors=[x for x in range(1<<len(E)) if all((x&row).bit_count()<=1 for row in inc)]
    assert len(errors)<=200
    aggregate=0
    for anchors in range(128):
        t=anchors.bit_count()
        if t>2:continue
        observed=set()
        for mask in range(1<<n):
            before=mask>>7
            if t+2*(mask&127&~anchors).bit_count()+before>2:continue
            pred=sum((((mask>>a)^(mask>>b))&1)<<j for j,(a,b) in enumerate(E))
            aggregate+=1
            for e in errors:
                assert pred^e not in observed
                observed.add(pred^e)
    print(n,len(E),len(errors),aggregate,aggregate*len(errors))
counts=Counter()
sixbad=[]
for m in range(501):
    u,cost,a,b,t=split(m)
    assert u<=5
    gap=15+cost-(12*(m+8)+6)//7
    if m>=30:
        assert u==0 and gap<=2
        counts[gap]+=1
        q=(-m)%7
        diff=15+11*q+12*((m-q*6)//7)-(12*(m+8)+6)//7
        if diff>2:sixbad.append((m,q,diff))
print("overhead",sorted(counts.items()),"old failure",sixbad[:4])
print("units",units)
