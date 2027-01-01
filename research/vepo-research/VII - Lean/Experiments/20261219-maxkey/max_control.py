"""Maximal query classes on all 64 forward-edge subsets on four IDs."""
from collections import defaultdict
from itertools import combinations,product
from bank_control import rows,winner

def maximum(g,w):
    return tuple(x for x in dict.fromkeys(w) if all(x==y or x not in g[y] for y in w))

def common(g,w):
    return set.intersection(*(set(g[x]) for x in w))

def answer(g,w):
    p=winner(g,w) if len(w)>=2 else None
    return p[1] if p else None

def sweep():
    n=unsafe=lost=0
    ids=range(4)
    for mask in range(64):
        dag={x:[] for x in ids}
        for i,(x,y) in enumerate(combinations(ids,2)):
            if mask&(1<<i):
                dag[y].append(x)
        g=rows(dag)
        failure=defaultdict(set)
        classes=set()
        for j in range(2,5):
            for w in product(ids,repeat=j):
                n+=1
                u=maximum(g,w)
                if len(u)<2:
                    continue
                classes.add(u)
                if answer(g,u)!=answer(g,w):
                    failure[u].add(j-len(u))
                    lost+=int(answer(g,w) is None)
        for u in classes:
            b=answer(g,u)
            choices=set.union(*(set(g[x]) for x in u))
            for k in range(5-len(u)):
                change=any(answer(g,u+(x,)*k)!=b for x in choices)
                assert change==any(i<=k for i in failure[u])
            if b is None:
                assert not failure[u]
                continue
            targets=common(g,u)
            pointwise=all(b in g[x] and all(g[x][b]<=g[x][c]
                          for c in targets if c in g[x]) for x in choices)
            assert pointwise==(len(targets)==1 and all(b in g[x] for x in choices))
            unsafe+=int(not pointwise)
            # Any reachable candidate in a four-node DAG costs at most three per input.
            assert pointwise==all(answer(g,u+(x,)*(3*len(u)+1))==b for x in choices)
    return n,unsafe,lost

if __name__=="__main__":
    print("words, unsafe nonempty classes, disappearances",sweep())
    g={0:{0:0,2:1},1:{1:0,2:1},2:{2:0},3:{3:0,4:1},4:{4:0,3:1}}
    u=(0,1)
    assert maximum(g,u+(3,4))==u and answer(g,u+(3,4)) is None
    assert all(answer(g,u+(x,x))==2 for x in (0,1))
    t={0:{0:0,2:1,3:1},1:{1:0,2:1,3:1},2:{2:0},3:{3:0}}
    assert maximum(t,u+(2,3))==u and answer(t,u+(2,3)) is None
    assert all(answer(t,u+(x,x)) is not None for x in range(4))
    print("detached cycle, two sinks passed")
