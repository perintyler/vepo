from itertools import product
from math import comb
from fractions import Fraction as F
from forecast_plan import forecast

used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def rules(depth):
    yield ()
    for b in range(1,depth+1):
        yield from product(tuple(rules(depth-b)),repeat=b+1)

def shape(rule):
    return tuple(shape(rule.after(j)) for j in range(rule.width+1)) if rule.width else ()

def paths(tree,n=0,k=0,c=1):
    if not tree:
        yield n,k,c
        return
    w=len(tree)-1
    for j,next_tree in enumerate(tree):
        yield from paths(next_tree,n+w,k+j,c*comb(w,j))

def rank(rows):
    basis={}
    for row in rows:
        for i in range(len(row)):
            v=row[i]
            if not v:continue
            if i not in basis:
                basis[i]=[F(x,v) for x in row]
                break
            row=[a-v*b for a,b in zip(row,basis[i])]
    return len(basis)

def inspect(tree):
    leaves=list(paths(tree))
    h=max(n for n,k,c in leaves)
    charge((h+1)**2*len(leaves)*10)
    assert sum(c*2**(h-n) for n,k,c in leaves)==2**h
    # Coefficients on a full h-panel count basis, columns scaled by binom(h,i).
    rows={}
    for n,k,c in leaves:
        entry=rows.setdefault((n,k),[0]*(h+1))
        for extra in range(h-n+1):
            entry[k+extra]+=c*comb(h-n,extra)
    plain=list(rows.values())
    sym=[[a+b for a,b in zip(v,reversed(v))] for v in plain]
    assert rank(plain)==h+1
    assert rank(sym)==h//2+1
    exact=all(len({abs(2*i-h) for i,x in enumerate(v) if x})==1 for v in plain)
    assert exact==all(n==h or (n==h-1 and 2*k==n) for n,k,c in leaves)
    return h,len(rows),exact

cases=[inspect(t) for t in rules(3)]
print('trees',len(cases),'unlabeled reversible',sum(e for h,r,e in cases))
r=forecast(F(1,2),F(3,4),64,16,batches=2,width=3)
print('purchase',inspect(shape(r)),list(paths(shape(r))))
print('charged incl replay',used*2)
