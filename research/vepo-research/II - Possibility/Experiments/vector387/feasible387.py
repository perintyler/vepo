from context366 import data,Work
from proof384 import targets
from collections import defaultdict
def possible(R,Q,w):
    occ=defaultdict(list)
    for c in R:
        assert len(c)>=2
        for x in c:occ[x].append(c)
    def walk(F):
        w.charge("branches",1,250000)
        if not (U:=Q-set(map(abs,F))):
            w.charge('yield',1,100000)
            yield frozenset(F&Q);return
        v=min(U,key=lambda i:(-len(occ[i])-len(occ[-i]),i))
        for x in [v,-v]:
            T=F|{x};todo=[x];bad=False
            while todo and not bad:
                for c in occ[-todo.pop()]:
                    w.charge("scan",len(c))
                    if T.intersection(c):continue
                    row=[i for i in c if -i not in T]
                    if not row:bad=True;break
                    if len(row)==1:
                        T.add(row[0]);todo.append(row[0])
            if not bad:yield from walk(T)
    return set(walk(set()))
if __name__=='__main__':
    V,C,rep,R,L=data();w=Work()
    Q=set().union(*targets())
    print(sorted(Q))
    print(len(possible(R,Q,w)),w)
