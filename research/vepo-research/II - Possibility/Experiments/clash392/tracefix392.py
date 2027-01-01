from context366 import data,Work
from gate364 import units
from collections import defaultdict,deque,Counter
def attempt(R,X,G,Y,w):
    H=G-X-Y
    domains={};inc=defaultdict(list)
    for j,c in enumerate(R):
        w.charge('boundary',len(c))
        if set(c)&G:continue
        removed={-x for x in c if -x in G}
        domains[j]={s for s,F in enumerate((X,Y))if removed<=F}
        for x in c:
            if -x not in G:inc[x].append(j)
    def mark(j):
        for x in R[j]:
            if -x in G or -x in X or x in Y:continue
            for k in inc[-x]:
                w.charge("arcs",1)
                yield k,x
    owner={j:None for j in domains if 1 not in domains[j]}
    queue=deque(owner)
    while queue:
        j=queue.popleft()
        if 0 not in domains[j]:
            route=[]
            while True:
                route.append(R[j])
                if owner[j]is None:break
                j,_=owner[j]
            return tuple(route)
        for k,x in mark(j):
            if k not in owner:
                owner[k]=(j,x);queue.append(k)
    keep={x for j in owner for x in R[j]if -x not in G|X}
    assert all(0 in domains[j] if j in owner else 1 in domains[j]for j in domains)
    for j in domains:
        facts=X if j in owner else Y
        for x in R[j]:
            if -x in facts:continue
            assert -x not in G
            if j in owner:assert x in keep
            else:assert -x not in keep
    return [G,H,keep]
from pools391 import pools,targets,product
def one(R,L,h,i,g,side,w):
    (path,p),=pools(R,h,w)
    X=units(R,{-x for x in path}|({g}if side==0 else set()),w)
    Y=units(R,set(path)|({g}if side==1 else set()),w)
    if not X or not Y:print("excluded",i,g,side);return
    results=Counter()
    for m in range(1,(1<<len(path))-1):
        S={x if m>>j&1 else -x for j,x in enumerate(path)}
        U=units(R,S|{g},w)
        if U is None:continue
        extra=U-X-Y
        P=attempt(R,X,U,Y,w)
        results[(tuple(sorted(extra)),P if isinstance(P,tuple) else ())]+=1
    print(i,g,side,len(results))
    for k,n in results.most_common(6):print(n,k)
if __name__=='__main__':
    V,C,rep,R,L=data();B=targets()
    w=Work()
    for i,g,s in [(1,1604,1),(1,1607,1),(2,1418,0),(4,1550,0),(4,1579,0),(6,1550,0)]:
        one(R,L,B[i],i,g,s,w)
    print(w)
