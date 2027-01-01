from pivot382 import *
from itertools import combinations
def packs(P,L):
    labels=set().union(*(L[x]for x in P))
    return {frozenset(v for v in P if L[v]<=set(t)) for n in [1,2] for t in combinations(sorted(labels),n)}
def extend(L,R,U,H,w):
    for P,G in inspect(L,R,U,H,w):
        g=G|{t for t in packs(P,L)if len(t)>1}
        yield from inspect(L,R,P,g,w)
def run():
    V,C,rep,R,L=data()
    U,H=sweep(L,R,Work())
    w=Work();drop={952,1616,1787}
    for P,G in extend(L,R,U-drop,H,w):
        print("open",sorted(P),len(G))
        for c in R:
            if len(set(map(abs,c))&P)>1:print(c)
    print(w)
if __name__=='__main__':run()
