from clause478 import *
from random import Random
import ast

def dual(W,Q,L):
    rng=Random(479)
    best=(-1,None)
    for offset in range(10):
        remaining=W.copy()
        order=list(range(len(Q)))
        if offset:rng.shuffle(order)
        price=[0]*len(Q)
        for j in sorted(order,key=lambda j:Q[j].bit_count()):
            m=Q[j]
            L.charge("dual",m.bit_count())
            v=min(remaining[b] for b in bits(m))
            price[j]=v
            for b in bits(m):remaining[b]-=v
        total=sum(price)
        if total>best[0]:best=total,price
    return best

def optimize(D,L,verbose=False,seed=None):
    G,info,_,_=graph(D,L)
    memo={}
    def local(n,permitted):
        key=n,permitted
        if key not in memo:
            _,W,Q,C,_=D[n]
            L.charge("local",1,200000)
            z=hit(C|{q for j,q in enumerate(Q) if not permitted>>j&1},W,L)
            memo[key]=sum(W[b] for b in bits(z)),z
        return memo[key]
    base={n:local(n,0) for n in D}
    cost={}
    gap={}
    value={}
    group=Counter()
    for n,(_,W,Q,C,_) in D.items():
        total,price=dual(W,Q,L)
        gap[n]=base[n][0]-total
        assert gap[n]>=0
        cost[n]=base[n][0]-local(n,(1<<len(Q))-1)[0]
        for v,(i,mask) in info.items():
            if i==n:
                group[i]|=v
                value[v]=sum(price[z.bit_length()-1] for z in bits(mask))
    if verbose:print("dual slack",sum(gap.values()),"charged",sum(bool(v) for v in value.values()),flush=True)
    best=0
    answer={}
    def update(sel):
        nonlocal best,answer
        g=sum(base[n][0]-sum(D[n][1][b] for b in bits(mask)) for n,mask in sel.items())
        if g>best:
            best=g
            answer=sel
            if verbose:print("winner",g,sel,L["outer"],flush=True)
    if seed:
        bad={}
        for i,menu in seed.items():
            m,W,Q,C,X=D[i]
            assert all(menu&c for c in C)
            bad[i]=m,[x for x,k in X.items() if not Q[k.bit_length()-1]&menu]
        assert all(not conflict(bad[i],bad[j],L) for i,j in combinations(seed,2))
        update(seed)
    def score(r):
        permitted=Counter()
        for v in bits(r):
            n,m=info[v]
            permitted[n]|=m
        plans={n:local(n,m) for n,m in permitted.items()}
        update({n:p for n,(w,p) in plans.items() if w<base[n][0]})
    # Sort by price once for fast greedy independent color classes.
    order=sorted(G,key=lambda i:(-value[i],G[i].bit_count()))
    relabel={v:1<<k for k,v in enumerate(order)}
    def rel(m):return sum(relabel[b] for b in bits(m))
    back={k:v for v,k in relabel.items()}
    graph2={relabel[v]:rel(z) for v,z in G.items()}
    price={relabel[v]:z for v,z in value.items()}
    by={n:rel(z) for n,z in group.items()}
    def color(p):
        z=0
        L.charge("color",p.bit_count())
        while p:
            z+=price[p&-p]
            allowed=p
            while allowed:
                u=allowed&-allowed
                p^=u
                allowed&=p&~graph2[u]
        return z
    def search(r,p,paid):
        L.charge("outer",1,200000)
        pool=r|p
        loose=0
        slack=0
        L.charge("length",len(by))
        for n,m in by.items():
            if m&pool:
                loose+=cost[n]
                slack+=gap[n]
        if loose<=best or slack+paid+color(p)<=best:return
        if p:
            L.charge("pivot",p.bit_count())
            b=max(bits(p),key=lambda i:(value2(i,p)))
            if p&~graph2[b]!=b:
                search(r|b,p&graph2[b],paid+price[b])
                search(r,p^b,paid)
                return
        score(sum(back[i] for i in bits(pool)))
    def value2(i,p):
        return ((p&~graph2[i]).bit_count()-1)*(price[i]+1)
    search(0,sum(graph2),0)
    return best,{i:(0,answer.get(i,base[i][1])) for i in D}

def main():
    L,W=Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    E=Path(__file__).parent.parent
    targets={int(line.split()[1]):int(line.split()[2]) for line in (E/'overlap476'/'main.log').read_text().splitlines() if line.startswith('length ')}
    seed=dict(ast.literal_eval([s[6:] for s in (E/'slices477'/'keep.log').read_text().splitlines() if s.startswith("menus ")][-1]))
    try:
        D={n:catalog(ts[n],make(ts[n],C,W),L) for n in targets}
        z,plans=optimize(D,L,True,seed)
        print("result",z,12956-z)
    finally:print(dict(L))
if __name__=="__main__":main()
