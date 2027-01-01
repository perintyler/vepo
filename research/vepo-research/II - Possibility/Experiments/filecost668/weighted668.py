from support667 import *
from math import prod

def select(node,k):
    n,count,flips,children,disj=node
    assert 0<=k<count
    z=set(flips)
    for child in children:
        if disj:
            if k>=child[1]:k-=child[1]
            else:
                z.update(select(child,k))
                break
        else:
            k,index=divmod(k,child[1])
            z.update(select(child,index))

    return frozenset(z)

def weighted(start,weights,w):
    mode="reach"
    memo={}
    def visit(rows,depth):
        if depth>500:raise OverflowError("depth")
        w.charge("calls",1,200000)
        if rows in memo:return memo[rows]
        w.charge("nodes",1,150000)
        w.charge("cells",sum(map(len,rows)),2000000)
        value=branch(rows,depth)
        memo[rows]=value
        return value
    def assign(rows,pins,depth):
        state=propagate(rows,pins,w)
        if not state:return
        z,rest=state
        if mode=="reach":
            _,rest=reach(rest,w)
        child=visit(rest,depth+1)
        if child is None:return
        return (sum(weights[t] for t in z)+child[0],child[1],z,[child],False)
    def branch(rows,d):
        wrong=[e for e in rows if min(e)>0]
        if not wrong:return (0,1,frozenset(),[],False)
        parts=list(split(rows,w))
        if len(parts)>1:
            children=[visit(R,d+1) for Y,R in parts]
            if None in children:return
            w.charge("arcs",len(parts),400000)
            return (sum(c[0] for c in children),prod(c[1] for c in children),frozenset(),children,False)
        clause=min(wrong,key=lambda e:(len(e),sorted(e)))
        freq=Counter(t for r in wrong for t in r)
        v=min(clause,key=lambda i:(-freq[i],i))
        w.charge("arcs",2,400000)
        opts=[c for t in [v,-v] if (c:=assign(rows,{t},d)) is not None]
        if not opts:return
        best=min(t[0] for t in opts)
        opts=[t for t in opts if t[0]==best]
        return (best,sum(t[1] for t in opts),frozenset(),opts,True)
    if mode=="reach":
        _,start=reach(start,w)
    return assign(start,{i for e in start if len(e)==1 for i in e},0)

