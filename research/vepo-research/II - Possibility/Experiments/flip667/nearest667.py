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
    assert len(z)==n
    return frozenset(z)

def compile_min(start,mode,w):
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
        return (len(z)+child[0],child[1],z,[child],False)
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
def check(p,j,V,B,T,D,x,r):
    F=flips(B,T,D,x)
    results=[]
    for mode in ["reach","direct"]:
        w=Work()
        try:node=compile_min(F,mode,w)
        except (OverflowError,RecursionError) as e:
            print('unknown',p,j,mode,repr(e),dict(w));continue
        assert node and node[0]<=r[3]
        print("solution",p,j,mode,r[3],*node[:2],dict(w))
        results.append(node[:2])
        masks=set()
        for k in range(node[1]) if node[1]<=512 else [0,node[1]//2,node[1]-1]:
            z=select(node,k)
            assert z not in masks
            masks.add(z)
            y={i:x[i]^(i in z) for i in V}
            assert valid(y,B|T) and labels(y,D)==labels(x,D)
        if mode=="reach":
            print("winner",json.dumps([p,j,node[0],node[1],sorted(select(node,0))]))
    assert len(set(results))<=1

if __name__=='__main__':
    for args in samples():check(*args)
