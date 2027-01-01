from heapq import heappush,heappop
from collections import defaultdict,Counter
from anchor358 import breadth,replay,Work
from scope356 import cases
from refine350 import refine
from cuts340 import regions
from fractions import Fraction
def derivations(L,R,cost,w):
    occ=defaultdict(list)
    for j,c in enumerate(R):
        for x in c:occ[x].append(j)
    remain={x:len(occ[-x]) for v in L for x in [v,-v]}
    queue=[];proof={};direct={};sat=set()
    def ready(x):
        if remain[x] or abs(x)in proof:return
        H=set().union(*(direct[j]for j in occ[-x]))
        H.add(x)
        w.charge('support',len(H))
        heappush(queue,(sum(cost[abs(y)]for y in H),x,H))
    for x in remain:ready(x)
    while queue:
        n,x,H=heappop(queue)
        if abs(x)in proof:continue
        proof[abs(x)]=H
        for j in occ[x]:
            if j in sat:continue
            sat.add(j);direct[j]=H
            for y in R[j]:
                remain[-y]-=1;ready(-y)
    return proof
def solve(L,R,rep,U,F):
    w=Work();cost=Counter(rep.values())
    def price(H):return sum(cost[abs(y)]for y in H)
    proof=derivations(L,R,cost,w)
    print("proved",len(proof),len(L),w)
    def show(H):
        return [x for v in proof if v in {abs(i)for i in H}for x in [v if v in H else -v]]
    def restrict(H):
        return replay(L,R,2,[(1 if x>0 else -1,{abs(x)})for x in show(H)],w)
    def wide(V,C):
        return [p for p in regions(V&U,C,w) if breadth(p,L)>2]
    parts=wide(set(L),R)
    print("regions",[(sorted(p),breadth(p,L))for p in parts])
    hot=set().union(*parts)
    rows=[c for c in R if len({abs(x)for x in c}&hot)>=2]
    print("costs",sorted((v,price(proof[v])if v in proof else -1)for v in hot))
    for c in rows:print("support",c,[(x,price(proof[abs(x)]))for x in c if x in proof.get(abs(x),())])
    H=set()
    for j in range(50):
        B,C=restrict(H)
        parts=wide(B,C)
        if not parts:break
        hot=set().union(*parts)
        rows=[c for c in C if len({abs(x)for x in c}&hot)>=2]
        options=[]
        for x in sorted(set().union(*map(set,rows))):
            K=proof.get(abs(x),set())
            if x not in K or K<=H:continue
            w.charge('score',sum(map(len,rows)))
            cut=sum(bool(K.intersection(c))for c in rows)
            options.append((Fraction(price(K-H),cut),price(K-H),x))
        if not options:break
        _,_,x=min(options)
        H.update(proof[abs(x)])
        print('pick',x,price(H),len(hot),len(rows))
    B,C=restrict(H);parts=wide(B,C)
    print('plan',price(H),show(H),flush=True)
    print('left',list(map(len,parts)),w,flush=True)
    for p in parts:
        wk=Work();A,T=refine({v:L[v]for v in B},C,wk,2,p,F)
        print('refine',len(A),breadth(A,L),wk)
    return H
def inputs():
    key,V,C,rep,R,L,*_=next(r for r in cases()if r[0]=='global'and len(r[1])==2183)
    w=Work()
    U,F=refine(L,R,w,2,set(L),set())
    print("residual",len(U),breadth(U,L),len(F),w,flush=True)
    return L,R,rep,U,F
if __name__=='__main__':solve(*inputs())
