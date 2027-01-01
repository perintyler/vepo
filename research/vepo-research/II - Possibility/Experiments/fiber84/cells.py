from unary import *
from itertools import product,combinations
def categories():
    types=[]
    for i,col in enumerate(P):
        parts=Counter()
        for m in col:
            key=m if any(sum(bool(s&m) for s in r[i])>1 for r in hi if finer(r,P)) else col[0] if False else 0
            parts[key]+=1
        types.append([(m or next(z for z in col if all(sum(bool(s&z) for s in r[i])==1 for r in hi if finer(r,P))),n) for m,n in parts.items()])
    for y in product(*types):yield tuple(a for a,b in y),math.prod(b for a,b in y)
def score(clauses,c,chosen):
    return max(sum(m for r,m in clauses if not any(x&s and s&chosen for s in r)) for x in bits(c))
def minimize(clauses,c,n):
    return min((score(clauses,c,sum(y)),sum(y)) for y in combinations(bits(c),min(n,c.bit_count())))
def solve(cell):
    single,many,total=categorize(hi,cell)
    other,lower,n=categorize(lo,cell)
    assert all(r==s for r,s in zip(many,lower)) and len(many)==len(lower)
    for t,w in lo.items():
        if not finer(t,P):continue
        scope=[i for i,r in enumerate(t) if sum(bool(x&cell[i]) for x in r)>1]
        if len(scope)>=2:assert 6 in scope and t[6]==(2,4,8,49)
    assert single[6]==[((2,61),1)]
    assert all(single[p]==other[p] for p in single if p!=3)
    assert other[3]==[((63,64),1)] and cell[3]==127
    assert cell[9]==15 and 9 not in single
    joint=sum(w for s,w in many)
    return [joint+sum(minimize(v,cell[i],j)[0] for i,v in single.items()) for j in range(1,6)]
if __name__=='__main__':
    print('outside',[(w,[(i,r) for i,r in enumerate(t) if len(r)>1]) for t,w in hi.items() if not finer(t,P)])
    hist=Counter()
    for c,w in categories():
        ks=solve(c)
        hist[ks[0]]+=w
        print(w,ks)
    print('hist',hist)
    for k in range(43,51):print(k,size(P)+sum(w for a,w in hist.items() if a>k))
