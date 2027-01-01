from paths import *
def exact_table(f,L,hi,w):
    n=hi.bit_count()
    idx={b:1<<i for i,b in enumerate(bits(hi))}
    def index(x):return sum(idx[b] for b in bits(x&hi))
    a,b=[0]*(1<<n),[0]*(1<<n)
    for m,v in f.old.items():a[index(m)]+=v
    for m,v in f.new.items():
        if not m&~hi:b[index(m)]+=v
    for j in bits((1<<n)-1):
        for i in range(1<<n):
            if i&j:
                a[i]+=a[i^j]
                b[i]+=b[i^j]
    w['zeta']+=n*(1<<n)
    U=(1<<n)-1
    dp=[1]+[0]*U
    for i in range(1,U+1):
        if a[U^i]+b[i]>=f.total-L:
            w['arc']+=i.bit_count()
            dp[i]=sum(dp[i^v] for v in bits(i))
    return lambda x:dp[index(x)]
def count(f,L,p,w):
    result=0
    for b,rel,c in boundary(f,p,L,w):
        lo,avoid,*_=rel
        free=f.U&~(lo|avoid)
        funcs=[]
        for d,hi in zip(orientations(f),(lo|free,(avoid^b)|free)):
            funcs.append((lambda x:factorial(x.bit_count())) if exact(d,L,0,hi,w) else exact_table(d,L,hi,w))
        x=free
        while True:
            result+=funcs[0](lo|x)*funcs[1](f.U^b^(lo|x))
            if not x:break
            x=(x-1)&free
    return result
if __name__=='__main__':
    for tag in ['192','216']:
        f,path,L=get(tag)
        w=Counter()
        print(tag,count(f,L,plan(tag),w),w)
    rng=Random(12301)
    from itertools import permutations
    from migration_order import Scheduler,Budget
    num=0
    for n in range(2,8):
        for _ in range(10):
            m=[rng.randrange(1<<n) for i in range(5)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in [-1,1]]
                g.append([(rng.randrange(5),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            s=Scheduler(list(range(n)),f.a,f.b,Budget())
            p=s.solve()
            if p['lower']!=p['upper'] or not p['core']:continue
            L=p['lower']
            # use the direct recurrence on the whole Boolean lattice
            result=CounterDP(f,L,Counter()).count(f.U)
            brute=sum(max(f.cost(x) for x in accumulate(order,or_))<=L for order in permutations(bits(f.U)))
            assert result==brute
            num+=1
    print('tiny',num)
