from collections import Counter
from itertools import product,combinations_with_replacement
from functools import cache
C=Counter()
def step(k,n=1):
    assert C.total()+n<=5000000 and C['state']+C['scs']<399999
    C[k]+=n
# Quoted pin, request/reply commas, row wrapper minus the separator saved in the first file.
H=187
def terms(edge,p,b):
    x,y=edge
    return min(p[x],p[y])-H,p[x]+p[y]-H-b[edge]
def controller(E,p,b,reverse=False):
    V=set()
    U=set(range(len(E)))
    K=[terms(e,p,b) for e in E]
    while U:
        cross=[i for i in U if len(V.intersection(E[i]))==1]
        fresh=[i for i in U if V.isdisjoint(E[i])]
        options=cross or fresh or U
        i=max(options,key=lambda i:(K[i] if not reverse else tuple(-v for v in K[i]),-i))
        x,y=E[i]
        if x not in V and y not in V:s='b'
        elif y in V and (x not in V or p[x]<=p[y]):s='x'
        else:s='y'
        U.remove(i)
        if (yield i,s):V.update((x,y))
    yield None
def simulate(E,p,b,live,reverse=False):
    T=controller(E,p,b,reverse)
    action=next(T)
    seen=set()
    cost=files=0
    order=[]
    distinct=set()
    while action is not None:
        step('replay')
        i,j=action
        assert i not in distinct
        distinct.add(i)
        x,y=E[i]
        assert j=='b' or (y if j=='x' else x) in seen
        order.append(action)
        if live>>i&1:
            cost+=b[x,y] if j=='b' else p[x if j=='x' else y]
            files+=1+(j=='b')
            seen.update((x,y))
        else:cost+=362
        action=T.send(live>>i&1)
    assert len(distinct)==len(E)
    return cost,files,order
def check(E,p,b,robust=True):
    @cache
    def solve(left,V):
        step('state')
        if not left:return 0,0
        v=f=10**9
        for i,(x,y) in enumerate(E):
            if not left>>i&1:continue
            step('branch')
            d,g=solve(left^(1<<i),V|1<<x|1<<y)
            choices=[b[x,y]]
            if V>>x&1:choices.append(p[y])
            if V>>y&1:choices.append(p[x])
            v=min(v,d+min(choices))
            f=min(f,g+1+(len(choices)==1))
        return v,f
    for L in range(1<<len(E)):
        v,f=solve(L,0)
        goal=v+362*(len(E)-L.bit_count())
        cost,files,order=simulate(E,p,b,L)
        if robust:assert (cost,files)==(goal,f),(E,L,order,cost,goal)
        if files!=f or cost!=goal:return L,order,cost,goal
        C['masks']+=1
    solve.cache_clear()
P=(330,380,389,331)
B={(0,2):532,(0,3):474,(1,2):576,(1,3):524}
E=((0,2),(0,2),(1,2),(0,3),(1,3),(1,3))
if __name__=='__main__':
    for n in range(1,7):
        for edges in combinations_with_replacement(B,n):check(edges,P,B)
    print('multi',C)
    for flags in product(range(2),repeat=4):
        p=(330,380,330+50*flags[0],331,389,331+58*flags[1])
        b={(x,y):p[x]+p[y]-H-6*int(p[x]==380 and p[y]==389) for x in range(3) for y in range(3,6)}
        # vary ordering of the physical mask coordinates
        edges=tuple(sorted(b,key=lambda v:(v[flags[2]],v[1-flags[2]]),reverse=bool(flags[3])))
        check(edges,p,b)
    print('square',C)
    vals=[simulate(E,P,B,a) for a in range(64)]
    bad=[simulate(E,P,B,a,True) for a in range(64)]
    print('orders',sum(x for x,y,z in vals),sum(y for x,y,z in vals),Counter(v[0]-w[0] for v,w in zip(bad,vals)))
    print('end',C)

