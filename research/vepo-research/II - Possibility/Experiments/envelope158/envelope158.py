from mix157 import *
from itertools import combinations,permutations
from functools import lru_cache
def keep(B,A):
    return all(any(dominates(a,b) for a in A) for b in B)
def extend(L,v):
    if any(dominates(a,v) for a in L):return L
    return tuple(sorted([a for a in L if not dominates(v,a)]+[v]))
def compress(orders,le,w):
    result={}
    for L,q in orders.items():
        if any(le(M,L) for M in result):continue
        result={M:r for M,r in result.items() if not le(L,M)}
        result[L]=q
        if len(result)>256:raise OverflowError('width')
    w['width']=max(w['width'],len(result))
    w.charge('labels',len(result),350000)
    return result
def solve_paths(G,w):
    g=G[0]
    layer={0:{():()}}
    @lru_cache(maxsize=250000)
    def le(B,A):
        w.charge('comparisons',len(B)*len(A))
        return keep(B,A)
    @lru_cache(maxsize=250000)
    def add(A,v):
        w.charge('contacts',len(A))
        return extend(A,v)
    for i in range(g.n):
        children={}
        for x,paths in layer.items():
            for j in bits(g.U^x):
                if g.pred[j]&~x:continue
                y=x|j
                if y not in children:
                    w.charge('ideals',1,120000)
                    for k,h in enumerate(G):w.charge(str(k),len(h.old)+len(h.new))
                    children[y]=(tuple(h.cost(y) for h in G),{})
                v,row=children[y]
                w.charge('extensions',len(paths))
                for L,q in paths.items():
                    M=add(L,v)
                    if M not in row:
                        w.charge('temporary',1,1000000)
                        row[M]=q+(j,)
        layer={y:compress(row,le,w) for y,(v,row) in children.items()}
    le.cache_clear()
    add.cache_clear()
    return layer[g.U]
def dot(p,v):return sum(x*y for x,y in zip(p,v))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
def vertices(B,w):
    unit=((1,0,0),(0,1,0),(0,0,1))
    pts=set(unit)
    for b in B:
        lines=list(unit)+[sub(b,v) for v in B if b<v]
        for x,y in combinations(lines,2):
            w.charge('vertices',1,2000000)
            p=cross(x,y)
            if max(p)<=0:p=tuple(-v for v in p)
            if min(p)>=0 and sum(p):pts.add(p)
    return pts
def opt(labels,w):
    pts=set().union(*(vertices(B,w) for B in labels))
    w.charge('forms',len(pts)*sum(map(len,labels)))
    table={p:[max(dot(p,v) for v in A) for A in labels] for p in pts}
    z={p:min(a) for p,a in table.items()}
    scores=[]
    for i,A in enumerate(labels):
        scores.append(max((Fraction(row[i]-z[p],sum(p)),p,A) for p,row in table.items()))
    return min(scores)
def run():
    for t,G,r,P,opts in instances():
        if t not in ['126','216']:continue
        w=Work()
        try:
            labels=solve_paths(G,w)
            assert w['ideals']+1==r['valid']
            for L,q in labels.items():
                assert G[0].legal(q) and tuple(front(G,q))==L
            score,p,A=opt(labels,w)
            print(t,len(labels),str(score),p,A,[j.bit_length()-1 for j in labels[A]],dict(w),flush=True)
            if len(labels)<=20:print(list(labels),flush=True)
        except OverflowError as ex:print(t,ex,dict(w),flush=True)
if __name__=='__main__':run()
