from itertools import product
from functools import lru_cache
from collections import Counter

sizes = Counter()
def leq(y,t):
    return all(a<=b for a,b in zip(y,t))
def join(zero,items):
    t=zero
    for y in items:
        t=tuple(map(max,t,y))
    return t

def evaluate(m,D,S,literal=False):
    zero=(0,)*D
    S=sorted(set(S),key=lambda y:(sum(y),y))
    assert S
    C={zero}
    for y in S:
        C.update([tuple(map(max,z,y)) for z in C])
    def answer(t):
        r=0
        for j,y in enumerate(S):
            yes=leq(y,t)
            if literal:
                word='1'.join('0'*y[i]+'0'*(m-1-t[i])+'1'+'0'*(m-1-t[i+1])+'0'*y[i+1]
                              for i in range(0,D,2))
                assert yes==('0'*m not in word)
            r |= int(yes)<<j
            sizes["cells"]+=1
        return r
    table={t:answer(t) for t in product(range(m),repeat=D)}
    rows=frozenset(table.values())
    assert len(rows)==len(C) and {table[c] for c in C}==rows
    # Triangular rational rank certificate.
    for i,y in enumerate(S):
        assert table[y]>>i==1
    fixed=0
    for j,y in enumerate(S):
        candidate=join(zero,(z for z in S if z!=y and leq(z,y)))
        if candidate!=y:
            assert table[candidate]^table[y]==1<<j
            fixed |= 1<<j
    assert len({v&fixed for v in rows})==len(rows)
    @lru_cache(None)
    def solve(family):
        sizes["states"]+=1
        if len(family)<=1:
            return 0
        best=len(S)+1
        for j in range(len(S)):
            left=frozenset(u for u in family if u>>j&1)
            if left and left!=family:
                best=min(best,1+max(solve(left),solve(family-left)))
        return best
    opt=solve(rows) if len(S)<=8 else None
    if opt!=None:
        assert (len(rows)-1).bit_length()<=opt<=fixed.bit_count()
    return (len(S),len(rows),fixed.bit_count(),opt)

for m in [2,3]:
    grid=list(product(range(m),repeat=2))
    for mask in range(1,1<<len(grid)):
        evaluate(m,2,[z for i,z in enumerate(grid) if mask>>i&1])
        sizes["subsets"]+=1
for b,k in product([1,2],[1,2]):
    m=2**b
    D=2*k
    for mode in ["free","copy","opposite"]:
        domain=list(product(range(m),repeat=D if mode=="free" else k))
        S=[z if mode=="free" else tuple(t for j in z for t in [j,j if mode=="copy" else m-1-j])
           for z in domain]
        rank,states,fixed,opt=evaluate(m,D,S,True)
        if mode=="opposite":
            assert states==(m*(m+1)//2)**k+1 and fixed==rank==m**k
            assert opt in [None,rank]
        else:
            p=D if mode=="free" else k
            assert rank==states==m**p and fixed==p*(m-1)
            assert opt in [None,p*b]
        print(b,k,mode,rank,states,fixed,opt)

# All pairs of two-bit endpoints copied from up to three control bits.
for indexes in product(range(3),repeat=4):
    def y(z):
        digits=[(z>>i)&1 for i in indexes]
        return (2*digits[0]+digits[1],2*digits[2]+digits[3])
    S={y(z) for z in range(8)}
    rank,nrows,need,opt=evaluate(4,2,S,True)
    assert rank==2**len(set(indexes)) and need<=6 and opt<=4
    for t in product(range(4),repeat=2):
        got=[]
        for i in [0,1]:
            z=0
            for bit in dict.fromkeys(indexes[2*i:2*i+2]):
                trial=z | 1<<bit
                if leq(y(trial),t):
                    z=trial
                sizes["greedy probes"]+=1
            got.append(y(z)[i])
        assert tuple(got)==join((0,0),(a for a in S if leq(a,t)))
    sizes["wirings"]+=1
print(sorted(sizes.items()))
assert sizes["cells"]+sizes["greedy probes"]<=300000 and sizes["states"]<=100000
