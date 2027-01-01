from shift import *
def tiny():
    rng=Random(13501)
    counts=Counter()
    for n in range(2,8):
        for _ in range(16):
            m=[rng.randrange(1,1<<n) for i in range(6)]
            g=[[(rng.randrange(6),rng.choice([0]+[j*s for j in labels(v) for s in (-1,1)])) for i in range(2)] for v in m]
            f=Family(fixture=(g,m,n))
            C=f.old.most_common(1)[0][0]
            if C==f.U:continue
            w=Counter()
            rows,t,parts=guard(f,f.U,C,w)
            for O in bk.subsets(f.U^C):
                x,y=0,O|C
                if rows[0][0]<=0:
                    counts['cases']+=1
                    orders=permutations(bits(y))
                    brute=min(sum(map(f.cost,accumulate(q,or_))) for q in orders)
                    a=residual(f,0,O)
                    z,res=solve(a,safechain(a,w),w)
                    t=residual(f,O,y)
                    h=lighten(t)
                    r,q=solve(t,safechain(t,w),w)
                    counts['orders']+=factorial(y.bit_count())
                    assert brute==z+r+(f.cost(O)+h)*len(q)==sum(map(f.cost,accumulate(res+q,or_)))
    print('oracles',counts)
if __name__=='__main__':tiny()
