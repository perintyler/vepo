from context366 import data,Work
from gate364 import units
from collections import defaultdict,deque,Counter
def program(R,u,v,w):
    X,G,Y=[units(R,s,w)for s in [{-u,-v},{-u,v},{u,v}]]
    assert X and G and Y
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
            while True:
                print("clash",R[j],owner[j])
                if owner[j]is None:break
                j,_=owner[j]
            return
        for k,x in mark(j):
            if k not in owner:
                owner[k]=(j,x);queue.append(k)
    keep={x for j in owner for x in R[j]if -x not in G|X}
    assert all(0 in domains[j] if j in owner else 1 in domains[j]for j in domains)
    print("program",len(G),sorted(H),len(domains),len(owner),len(keep),sorted(keep)[:40],w)
    for j in domains:
        facts=X if j in owner else Y
        for x in R[j]:
            if -x in facts:continue
            assert -x not in G
            if j in owner:assert x in keep
            else:assert -x not in keep
    return G,H,keep
def apply(P,a,b):
    G,H,K=P
    def yes(x,S):return (abs(x)in S)==(x>0)
    if any(not yes(x,a)and not yes(x,b)for x in H):return
    F=G|{x for x in K if yes(x,a)}
    return (b-set(map(abs,F)))|{x for x in F if x>0}
if __name__=='__main__':
    V,C,rep,R,L=data()
    program(R,1024,952,Work())
