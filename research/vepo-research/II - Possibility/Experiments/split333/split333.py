from grow332 import *
from itertools import combinations,product
def subsets(D,L,w):
    cols={}
    for x in sorted(D):
        cols.setdefault(tuple(sorted(L[x])),[]).append(x)
    assert sum(map(len,cols))==files(D,L)
    lists=[[set(r)for n in range(1,len(g)+1)for r in combinations(g,n)]for g in cols.values()]
    for row in product(*lists):
        w.charge("projections",1,200000)
        yield set.union(*row)
def ties(D,t,i,C):
    return [(A&D,B&D)for A,B in sides(C,False)if max(map(t.get,A))==max(map(t.get,B))==i]
def legal(X,E,T):
    return all(not A<=E or not B&X or B&E for A,B in T)
def defer(D,X):
    if 1425 in D:
        return ({1550,1426} if 1425 in X else {1587})&X
    assert 2022 in D
    return {2022}&X
def plans(V,C,L):
    P,R=policy(V,sides(C,False),L,9,Work())
    Q,S=policy(V,sides(C,True),L,8,Work())
    assert not R and not S
    return P[::-1],Q
def main():
    _,_,_,V,C,L=data()
    p,q=plans(V,C,L)
    t={x:j for j,D in enumerate(p)for x in D}
    for i,D in enumerate(p):
        if files(D,L)<=8:continue
        T=ties(D,t,i,C)
        w=Work();stats=Counter()
        for X in subsets(D,L,w):
            H=defer(D,X);E=X-H
            w.charge('checks',len(T))
            assert legal(X,E,T) and max(files(E,L),files(H,L))<=8
            stats[files(E,L),files(H,L)]+=1
        print(i,len(T),stats,w)
    print('length',len(p),len(q))
if __name__=='__main__':main()
