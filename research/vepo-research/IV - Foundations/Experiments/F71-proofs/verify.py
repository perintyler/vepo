from fractions import Fraction as Q
from functools import cache
from random import Random
from itertools import product

charged = 0
def step(k=1):
    global charged
    charged += k
    assert charged<=105000
def sub(x):
    y=x
    while y:
        yield y
        y=(y-1)&x

def eliminate(rows,cols,p):
    # Normalize in the requested column order. Forget rows with a pivot.
    rows=list(rows)
    for j in cols:
        which=next((k for k,row in enumerate(rows) if row[j]),None)
        if which is None:continue
        z=rows.pop(which)
        z=[Q(v,z[j]) if not p else v%p for v in z]
        for k,x in enumerate(rows):
            if x[j]:
                r=tuple(a-x[j]*b for a,b in zip(x,z))
                rows[k]=r if not p else tuple(a%p for a in r)
        yield tuple(z)
    return rows

def cancel(rows,cols,p):
    it=eliminate(rows,cols,p)
    while True:
        try:next(it)
        except StopIteration as exc:return exc.value

def proof(F,p=0):
    # index 0 is fixed at 1
    n=len(F[0])
    masks=[sum(1<<j for j,x in enumerate(row) if j and x) for row in F]
    @cache
    def rec(unseen,t,b):
        step()
        known=[row for row,m in zip(F,masks) if not m&unseen]
        if t and b:
            for Z in sub(unseen):
                if Z.bit_count()>b:continue
                step()
                rows=rec(unseen^Z,t-1,b-Z.bit_count())
                known.extend(cancel(rows,[j for j in range(n) if Z>>j&1],p))
        return tuple(eliminate(known,range(n),p))
    return lambda t,b:bool(rec((1<<n)-2,t,b))

def graph(edges):
    @cache
    def rec(E,r):
        step()
        if not E:return 0
        if not r:return 999
        best=999
        for z in sub(E):
            step()
            left=E^z
            worst=0
            while left:
                c=left&-left
                while True:
                    vs={v for j,e in enumerate(edges) if c>>j&1 for v in e}
                    nxt=sum(1<<j for j,e in enumerate(edges) if left>>j&1 and vs.intersection(e))
                    if c==nxt:break
                    c=nxt
                worst=max(worst,rec(c,r-1))
                left^=c
            best=min(best,z.bit_count()+worst)
        return best
    return lambda t:rec((1<<len(edges))-1,t)

for name,E in [('path',[(i,i+1) for i in range(6)]),('star',[(0,i+1) for i in range(5)]),('cycle',[(i,(i+1)%5) for i in range(5)])]:
    U=max(max(t) for t in E)+1
    rows=[tuple([int(i==0)]+[int(i==x)-int(i==y) for x,y in E]) for i in range(U)]
    test=proof(rows)
    cut=graph(E)
    for r in range(1,4):
        val=cut(r)
        assert test(r,val) and not test(r,val-1)
    print(name,[cut(i) for i in range(1,4)],charged,flush=True)
V=[63,7,15,31,56,57,59]
family=V+[1<<i for i in range(6)]
F=[tuple(int(t==x|y)-int(t==x)-int(t==y) for t in V)
   for x in family for y in family if x<y and not x&y and x|y in family]
assert len(F)==7
test=proof(F)
print("chain",len(F),[next(b for b in range(7) if test(r,b)) for r in range(1,4)],charged,flush=True)

rng=Random(71)
for _ in range(12):
    F=[tuple(rng.randrange(2) for _ in range(4)) for j in range(4)]
    test=proof(F,2)
    @cache
    def solve(left,values,r,b):
        step()
        for a in F:
            if any(v and left>>i&1 for i,v in enumerate(a)):continue
            if sum(v*(values>>i&1) for i,v in enumerate(a))%2:return True
        if not r or not b:return False
        for z in sub(left):
            if z.bit_count()>b:continue
            if all(solve(left^z,values|a,r-1,b-z.bit_count()) for a in [0,*sub(z)]):
                return True
        return False
    for r,b in product(range(1,4),range(4)):
        assert test(r,b)==solve(14,1,r,b)
print("binary ok",charged)
