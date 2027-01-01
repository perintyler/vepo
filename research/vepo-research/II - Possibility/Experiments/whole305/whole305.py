from witness284 import Pair
from wide305 import *
from temporal286 import read
import sys
def graph(D,w):
    pair=Pair(D,w)
    P=pair.paths
    old=set(pair.tags)
    for i,p in enumerate(P):
        T=[list(targets(p,d.get(p,b'')))for d in D]
        for opts in sorted(set(T[0]+T[1])):
            J=[P.index(q)for q in opts if q in P]
            def valid(x):
                return opts not in T[x.get(i,0)]or sum(bool(D[x.get(j,0)].get(P[j]))for j in J)==1
            assert all(valid(dict.fromkeys(pair.V,t))for t in [0,1])
            pair.derive(({i}|set(J))&pair.V,('module',i,opts),valid)
    return pair,old
def costs(tag,D,plan):
    X=[]
    print(tag,replay(*D,plan,Work(),X.append))
    paid=[]
    for x,y in zip(X,X[1:]):
        paid.append(sum(len(b)for p,b in y.items()if x[p]!=b))
    print(tag,'bytes',sum(paid),max(paid),paid.index(max(paid))+1)
    return sum(paid),max(paid)
if __name__=='__main__':
    D=read(sys.argv[1])
    w=Work()
    pair,old=graph(D,w)
    L=pair.schedule(set())
    baseline=pair.schedule({k for row in pair.tags.values()for k in row if k and k[0]=='module'})
    print("graphs",len(old),len(pair.tags),max(map(len,baseline)),max(map(len,L)),w)
    print("peak",sorted(max(L,key=len)))
    a=costs('whole',D,dict(refs=REFS,batches=L,fragments={}))
    b=costs('chunks',D,json.loads(Path("research/possibility/visits.json").read_bytes()))
    assert a[0]==sum(len(D[1].get(pair.paths[i],b''))for i in pair.V)
    print("delta",b[0]-a[0],b[1]-a[1])
