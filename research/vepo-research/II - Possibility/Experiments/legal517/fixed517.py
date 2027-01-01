from legal517 import *
from visit_proof import implications,components
from ordinal_rules import reduce_clauses
def stable(V,C,w):
    rep={i:i for i in V}
    while True:
        G=implications(V,C,w)
        d={i:min(row) for row in components(G,w) for i in row}
        if all(i==j for i,j in d.items()):break
        C=sub(C,d)
        V=set(d.values())
        rep={i:d[j] for i,j in rep.items()}
    return rep,reduce_clauses(V,C,w)
if __name__=='__main__':
    A=[(-3,-2,1),(-3,-1,2),(-3,1,2),(-2,-1,3),(-2,1,3),(-2,3),(-1,3)]
    def rejected(C):
        try:quotient({1,2,3},C,Work())
        except ValueError:return True
        return False
    for c in A.copy():
        B=[r for r in A if r!=c]
        if rejected(B):A=B
    print('fixture',A,rejected(A),stable({1,2,3},A,Work()))
