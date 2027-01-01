from functools import cache
from itertools import product
states=0
def tick():
    global states
    assert states<500000
    states+=1
E=(-1,)*4
def forced(x):
    return (x[:2]==(1,1) or x[2:]==(1,1) or 0 in x[:2] and 0 in x[2:])
def put(x,i,a):return x[:i]+(a,)+x[i+1:]
@cache
def one(x,h):
    tick()
    if forced(x):return 0
    return 1+min(max(one(put(x,i,a),h) for a in range(2) if h[i] in (-1,a))
                 for i,b in enumerate(x) if b==-1)
def bound(x,h):return one(x[:4],h[:4])+one(x[4:],h[4:])
@cache
def ok(x,H,r):
    tick()
    if not H:return True
    if any(bound(x,h)>r for h in H):return False
    if len(H)==1 or (forced(x[:4]) and forced(x[4:])):return True
    for i,b in enumerate(x):
        if b!=-1:continue
        if all(ok(put(x,i,a),tuple(h for h in H if h[i] in (-1,a)),r-1) for a in (0,1)):return True
    return False
def trial(j,k):
    H=[put(put(E+E,1,a),(j,k)[a],b) for a,b in product(range(2),repeat=2)]
    @cache
    def fits(mask):
        return ok(E+E,tuple(h for i,h in enumerate(H) if mask>>i&1),6)
    singles=[1,2,4,8]
    if not all(map(fits,singles)):return None
    if any(fits(m) and fits(15-m) for m in range(1,8)):return 2
    return 3 if any(fits(m) for m in (3,5,6,9,10,12)) else 4
for j in (0,2,5):
    print(j,[(k,trial(j,k)) for k in (0,2,3,4,5,6,7)],flush=True)
print(states)

