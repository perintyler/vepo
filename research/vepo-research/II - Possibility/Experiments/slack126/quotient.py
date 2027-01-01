from small import *
def reduce_score(g,d,edges,n,w,memo,cap):
    if g>0:return factorial(n)
    B=g+sum(v for v in d.values() if v>0)
    if B<=0:return 0
    w.add('scans',len(edges)+len(d),40000000)
    live={j:v for j,v in d.items() if v>-B}
    F=Counter()
    linked=0
    for (k,m),weight in edges.items():
        if k:
            costs=sorted((max(0,-live[b]),b) for b in bits(m) if b in live)
            if len(costs)<2 or costs[0][0]+costs[1][0]>=B:continue
            m=sum(b for c,b in costs if c+costs[0][0]<B)
        elif sum(max(0,-live.get(b,-B)) for b in bits(m))>=B:continue
        F[k,m]+=weight
        linked|=m
    free=Counter(v for j,v in live.items() if not j&linked)
    key=bytes([n,128+g,len(free)]+[v+128 for v in sorted(free) for _ in range(free[v])]+[255]+[v+128 for j,v in live.items() if j&linked])
    key+=b''.join(bytes([k,weight,m.bit_count()])+bytes(labels(m)) for (k,m),weight in sorted(F.items()))
    if key in memo:return memo[key]
    w.add('states',1,cap)
    w.add('bytes',len(key),60000000)
    total=0
    seen=set()
    for j,v in live.items():
        if j&linked:mult=1
        else:
            if v in seen:continue
            seen.add(v)
            mult=free[v]
        w.add('arcs',1,30000000)
        if v+g>0:
            total+=mult*factorial(n-1)
            continue
        D=live.copy()
        del D[j]
        if j&linked:
            E=Counter()
            w.add('scans',len(F),40000000)
            for (k,m),weight in F.items():
                if not j&m:E[k,m]+=weight
                elif k or m.bit_count()==2:
                    for b in bits(m^j):D[b]-=weight
                else:E[k,m^j]+=weight
        else:E=F
        total+=mult*reduce_score(g+v,D,E,n-1,w,memo,cap)
    memo[key]=total
    return total
def directcheck():
    rng=Random(12601)
    for n in range(2,8):
        X=(1<<n)-1
        for _ in range(10):
            d={b:rng.randrange(-3,4) for b in bits(X)}
            F=Counter()
            for _ in range(5):
                m=rng.randrange(X+1)
                if m.bit_count()>1:F[rng.randrange(2),m]+=1
            def bad(t):
                return sum(d[b] for b in bits(t))>sum(v*(max(0,(t&m).bit_count()-1) if k else int(m&t==m)) for (k,m),v in F.items())
            ans=sum(any(map(bad,accumulate(order,or_))) for order in permutations(bits(X)))
            assert reduce_score(0,d,F,n,Limited(),{},200000)==ans
def run_count(tag,cap):
    f,L,lo,x=data(tag)
    z,d,G,F=inspect(f,L,x)
    w=Limited()
    assert all(d[b]==0 for b in bits(x^lo)) and not any(m&(x^lo) for _,m in F)
    n=lo.bit_count()
    try:
        count=reduce_score(0,{b:d[b] for b in bits(lo)},F,n,w,{},cap)
        ans=(factorial(n)-count)*sum(comb((x^lo).bit_count(),i)*(factorial(n+i)//factorial(n))*factorial(f.n-n-i-1) for i in range((x^lo).bit_count()+1))
        print(tag,ans,w,flush=True)
    except OverflowError as ex:print(tag,ex,w,flush=True)
if __name__=='__main__':
    directcheck()
    run_count('021',200000)
