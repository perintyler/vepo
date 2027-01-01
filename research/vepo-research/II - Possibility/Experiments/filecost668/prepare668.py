from weighted668 import *
from nearest667 import compile_min
from source668 import records
from repair_rules import toggle

def price(V,K,x,z):
    y=toggle(x,z)
    changed=[(p,n) for p,j,r,g,n in K if (holds(x,r) and holds(x,g))!=(holds(y,r) and holds(y,g))]
    return len({p for p,n in changed}),sum(n for p,n in changed),len(z)
def extension(V,F,K,x):
    chunks={}
    paths={}
    rows=set(F)
    start=max(V)+1
    for p,j,r,g,n in K:
        assert n>0
        bits={t for t in (r,g) if t!=TRUE}
        if not bits or -TRUE in bits or any(-t in bits for t in bits):continue
        terms=frozenset(-abs(t) if holds(x,t) else abs(t) for t in bits)
        token=(p,terms)
        chunks[token]=chunks.get(token,0)+n
        paths[p]=0
    for i,p in enumerate(sorted(paths)):paths[p]=start+i
    length={}
    for i,((p,terms),n) in enumerate(chunks.items(),start+len(paths)):
        if max(terms)<0:
            for t in terms:rows.add(frozenset((t,i)))
        else:rows.add(frozenset({-t for t in terms}|{i}))
        rows.add(frozenset((-i,paths[p])))
        length[i]=n
    return frozenset(rows),paths,length

def solve(p,j,V,B,T,D,x,r,K):
    F=flips(B,T,D,x)
    root=compile_min(F,'reach',Work())
    assert root[1]<512
    opts=[price(V,K,x,select(root,k)) for k in range(root[1])]
    G,P,L=extension(V,F,K,x)
    head=max(V)
    for mode in [0,1]:
        limits=[len(P)+1,sum(L.values())+1]
        l=len(V)+1
        a,b=(limits[1]*l,l) if not mode else (l,limits[0]*l)
        costs={i:1 for i in V}|{i:a for i in P.values()}|{i:n*b for i,n in L.items()}
        w=Work()
        try:plan=weighted(G,costs,w)
        except (OverflowError,RecursionError) as e:
            print('limit',p,j,mode,repr(e),dict(w))
            continue
        assert plan
        answers=set()
        for rank in range(plan[1]) if plan[1]<=512 else [0,plan[1]//2,plan[1]-1]:
            z=select(plan,rank)
            assert sum(costs[t] for t in z)==plan[0]
            mask=z&V
            assert mask not in answers
            answers.add(mask)
            A,N,s=price(V,K,x,mask)
            assert A*a+N*b+s==plan[0]
            y=toggle(x,mask)
            assert valid(y,B|T) and labels(x,D)==labels(y,D)
        best=min(opts,key=lambda e:(e[mode],e[1-mode],e[2]))
        assert plan[0]<=a*best[0]+b*best[1]+best[2]
        print('best',p,j,mode,best,(A,N,s),plan[1],dict(w))
        print('winner',json.dumps([p,j,mode,best,(A,N,s),plan[1],sorted(select(plan,0)&V)]))

if __name__=='__main__':
    data=dict(records())
    for args in samples():solve(*args,data[args[0]])
