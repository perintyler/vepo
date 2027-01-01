from blocks import *
def can_exceed(bag,budget,w):
    w['states']+=1
    if w['states']>2000000:raise OverflowError('states')
    charge(w,len(bag))
    unary=Counter()
    for (m,i),v in bag.items():
        if not m&(m-1):unary[m,i]+=v
    price=sum(min(v,unary[m,1]) for (m,i),v in unary.items() if i==0)
    if price>budget:return False
    if sum(v for (m,i),v in bag.items() if i==0)<=budget:return True
    if sum(v for (m,i),v in bag.items() if i==1)<=budget:return True
    weights=Counter()
    for (m,i),v in bag.items():
        charge(w,m.bit_count())
        for b in bits(m):weights[b]+=v if m&(m-1) else 4*v
    b=max(weights,key=lambda z:(weights[z],-z))
    for v in sorted((0,1),key=lambda y:unary[b,y]):
        cost=unary[b,v]
        if cost+price-min(unary[b,0],unary[b,1])>budget:continue
        child=Counter()
        charge(w,len(bag))
        for (m,i),p in bag.items():
            if not b&m:child[m,i]+=p
            elif i==v and m!=b:child[m^b,i]+=p
        if can_exceed(child,budget-cost,w):return True
    return False

def exact(f,L,x,z,w):
    if static(f,L,x,z,w):return True
    w['uncertain']+=1
    charge(w,len(f.old)+len(f.new))
    limit=f.total-L-1
    bag=Counter()
    for val,rows in enumerate([f.old,f.new]):
        for m,v in rows.items():
            if m&(~z if val else x):continue
            rest=m&(x^z)
            if rest:bag[rest,val]+=v
            else:limit-=v
    return not can_exceed(bag,limit,w)
def test():
    rng=Random(12101)
    f=Family(fixture=([[(1,1)],[(0,2)]],[1,2],2))
    assert exact(f,1,0,3,Counter()) and not static(f,1,0,3,Counter())
    for n in range(2,9):
        for _ in range(10):
            masks=[rng.randrange(1<<n) for _ in range(6)]
            g=[]
            for v in masks:
                guards=[0]+[i*s for i in labels(v) for s in [-1,1]]
                g.append([(rng.randrange(6),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,masks,n))
            p=[(1<<i)-1 for i in range(n+1)]
            L=max(map(f.cost,p))
            w=Counter()
            lim=gaps(f,p,L,exact,w)
            for i in range(n):
                for j in range(i+1,n+1):
                    worst=max(f.cost(p[i]|(x<<i)) for x in range(1<<(j-i)))
                    assert (j<=lim[i])==(worst<=L)
                    assert exact(f,worst,p[i],p[j],w)
                    if worst:assert not exact(f,worst-1,p[i],p[j],w)
if __name__=='__main__':
    test()
    for tag in cases:run(tag,exact,sys.argv[1])
