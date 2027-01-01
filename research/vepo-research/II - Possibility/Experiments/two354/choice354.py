from fixed353 import *
from pack354 import *
from random import Random
def choose(R,L,j,w):
    G={i:set()for i in L}
    up={i:{i}for i in L}
    down={i:{i}for i in L}
    def score(a,b):
        w.charge('offers',1)
        if b in down[a]:return 0
        if a not in down[b]:return 1
        return 1+files(down[b]&up[a],L)
    rng=Random(354+j)
    rows=project(set(),set(L),R)[1]
    if j:rng.shuffle(rows)
    for A,B in sorted(rows,key=lambda p:len(p[0])*len(p[1])):
        options=[(score(a,b),rng.random()if j else 0,a,b)for a in A for b in B]
        k,_,a,b=min(options)
        if k>3:return None
        G[a].add(b)
        if k==0:continue
        before=list(up[a]);after=list(down[b])
        w.charge('reach',len(before)*len(after))
        for x in before:down[x].update(after)
        for y in after:up[y].update(before)
    return G
def make(X,R):
    rep,C=quotient(set(range(1,len(X)+1)),R,Work())
    L=defaultdict(set)
    for i,v in rep.items():L[v].add(X[i-1])
    for j in range(5):
        w=Work()
        G=choose(C,L,j,w)
        print('select',j,bool(G),w,flush=True)
        if not G:continue
        H,rows,bad=tie(G,L,w)
        H,rows=partial(H,rows,L,bad,w)
        steps=pack(H,rows,L,w)
        print('packed',cost(steps,L),w,flush=True)
        times={v:i for i,row in enumerate(steps)for v in row}
        t={x:times[y]for x,y in rep.items()}
        assert set(t)==set(range(1,len(X)+1))
        assert all(max(t[-i]for i in c if i<0)>=min(t[i]for i in c if i>0)for c in R)
        assert t[1399]<t[2183]
        return t
    raise ValueError("no plan")
