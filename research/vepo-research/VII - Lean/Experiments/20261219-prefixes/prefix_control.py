"""Continuation distinction by forced targets and two additional vertices."""
from itertools import combinations,product
from bank_control import rows,winner
from max_control import maximum,common,answer

def costs(g,w):
    return {x:sum(g[i][x] for i in w) for x in common(g,w)}

def key(g,w):
    t=costs(g,w)
    return maximum(g,w),{x:y-min(t.values()) for x,y in t.items()}

def observe(g,w):
    u=maximum(g,w)
    return u,answer(g,w),answer(g,u)

def separate(dag,g,u,v):
    if observe(g,u)!=observe(g,v):
        return "immediate"
    h,t=costs(g,u),costs(g,v)
    if h.keys()!=t.keys():
        x=min(h.keys()^t.keys())
        w=(x,)*(h.get(x,t.get(x))+1)
        assert observe(g,u+w)!=observe(g,v+w)
        return "force"
    x=answer(g,u)
    if x is None:
        assert key(g,u)==key(g,v)
        return "same"
    for y in sorted(h):
        def deficit(cost):
            return cost[y]-cost[x]+int(x<y)
        a,b=deficit(h),deficit(t)
        if a==b:
            continue
        k=min(a,b)
        n=max(h[x],t[x])+2*k+1
        start=max(g)+1
        p=rows({**dag,start:[x,y],start+1:[start,y]})
        w=(start,)*n+(start+1,)*k
        assert (answer(p,u+w)==x)==(k<a)
        assert (answer(p,v+w)==x)==(k<b)
        assert observe(p,u+w)!=observe(p,v+w)
        return "pair"
    return "same"

def run():
    from collections import Counter
    counts=Counter()
    shifted=0
    ids=range(3)
    ws=list(product(ids,repeat=2))+list(product(ids,repeat=3))
    for mask in range(8):
        dag={x:[] for x in ids}
        for i,(x,y) in enumerate(combinations(ids,2)):
            if mask&(1<<i):
                dag[y].append(x)
        g=rows(dag)
        p=rows({**dag,3:[0,1],4:[2,3]})
        for u,v in combinations(ws,2):
            case=separate(dag,g,u,v)
            assert (key(g,u)==key(g,v))==(case=="same")
            counts[case]+=1
            if case=="same":
                shifted+=int(costs(g,u)!=costs(g,v))
                for s in ((0,),(4,),(4,3),(1,1,4)):
                    assert key(p,u+s)==key(p,v+s)
                    assert observe(p,u+s)==observe(p,v+s)
    print(counts,"shifted equal keys",shifted)
    assert shifted and counts["pair"]
    fork={0:[],1:[],2:[0,1],3:[0,1]}
    assert separate(fork,rows(fork),(2,3),(2,3,0))=="force"
    print("four-vertex support control passed")
    g=rows({1:[],0:[1],2:[0,1],3:[2,1]})
    u,v=(0,0),(0,0,0)
    for n in range(6):
        for w in product((0,1,2),repeat=n):
            assert observe(g,u+w)==observe(g,v+w)
    assert answer(g,u+(3,)*3)==1 and answer(g,v+(3,)*3)==0
    print("two-vertex switch and 364 short continuations with one neutral vertex")

if __name__=="__main__":
    run()
