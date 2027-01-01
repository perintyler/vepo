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
            return R[j]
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
from proof384 import targets
from itertools import product
from splice_proof import files
def investigate(L,R,B,rep):
    w=Work()
    for j,b in enumerate(B):
        assert files(b,L)>2
        F={m:units(R,set(m),w)for m in product(*[(-i,i)for i in sorted(b)])}
        U={m:f for m,f in F.items()if f is not None}
        print("support",j,sorted(b),len(U))
        for x,X in U.items():
            y=tuple(-v for v in x)
            if x>y or y not in U:continue
            Y=U[y];k=Counter()
            for z,G in U.items():
                if z in (x,y):continue
                H=frozenset(G-X-Y)
                P=attempt(R,X,G,Y,w)
                status='ok' if isinstance(P,list) else 'clash'
                if status=='ok'and set(map(abs,H))&set().union(*B):status='cross'
                k[(status,tuple(sorted(H)),()if isinstance(P,list)else P)]+=1
            print('orientation',x,len(k),k.most_common(8))
    print('cost',w)
if __name__=='__main__':
    V,C,rep,R,L=data()
    investigate(L,R,targets(),rep)
