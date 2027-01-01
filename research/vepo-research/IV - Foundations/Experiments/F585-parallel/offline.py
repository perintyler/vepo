from itertools import combinations, product
from math import log,comb
p=5
m=p*p
units=120*sum(comb(m,i) for i in range(4))+16**3*40+16000
assert units<=750000
rows=[{i for i in range(m) if f(i)==v} for f in
      (lambda i:i//p,lambda i:i%p,lambda i:(i%p-i//p)%p) for v in range(p)]
assert all(len(z)==p for z in rows)
def decide(R):
    candidates=set(range(m))
    for z in rows:
        if not z&R:candidates-=z
    out=candidates if len(candidates)<=2 else None
    positive=[z for z in rows[:p] if z&R]
    q=p
    w=m
    second=None
    if len(positive)<=2:
        ids=set().union(*positive)
        w+=len(ids)
        q+=len(ids)
        marked=ids&R
        if len(marked)<=2:second=marked
    answer=R if len(R)<=2 else None
    assert out==second==answer
    return q,w
print("single",len(rows),sum(map(len,rows)))
for h in range(4):
    a=[decide(set(r)) for r in combinations(range(m),h)]
    print(h,len(a),max(a))
def H(x):return x*log(1/x) if x else 0
def h(x):return x+H(x)
for masks in product(range(16),repeat=3):
    prob={}
    for i,v in enumerate([3,1,3,1,32]):
        z=tuple(r>>i&1 for r in masks)
        prob[z]=prob.get(z,0)+v/40
    L=len(prob)
    Hc=sum(map(H,prob.values()))
    w=sum(r.bit_count() for r in masks)
    assert (L-1)*log(4)/40<=Hc+1e-12
    assert Hc<=sum(h(r.bit_count()/4) for r in masks)+1e-12<=3*h(w/12)+2e-12
print("units",units)
