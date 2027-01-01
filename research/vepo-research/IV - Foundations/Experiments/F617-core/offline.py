from itertools import combinations,product
from functools import reduce
from operator import or_
def check(n,multi):
    E=list(combinations(range(n),2))
    cuts=[sum(1<<h for h,(a,b) in enumerate(E) if a<=i<b) for i in range(n-1)]
    U=(1<<n)-1
    alive=[sum(1<<h for h,(a,b) in enumerate(E) if not ((1<<a|1<<b)&s)) for s in range(U+1)]
    def options(x):
        return [sum(1<<t for t,row in enumerate(cuts) if not (x^row)&mask) for mask in alive]
    tab=[options(x) for x in range(1<<len(E))]
    full_count=0
    decrease=0
    for xs in product(range(len(tab)),repeat=multi):
        valid=[s for s in range(U+1) if all(tab[x][s] for x in xs)]
        f=min(s.bit_count() for s in valid)
        opt=[s for s in valid if s.bit_count()==f]
        union=reduce(or_,opt)
        assert union.bit_count()<=3*f and (union==U or union.bit_count()<=2*f)
        full_count+=union==U
        witness=union
        for v in range(n):
            if witness.bit_count()>=2*f+1:break
            witness|=1<<v
        decrease+=alive[witness]!=0
        if alive[witness]:
            for s in range(U+1):
                if s.bit_count()>f:continue
                vals=[sum(1<<i for i,t in enumerate(cuts) if not (x^t)&alive[s]&~alive[witness]) for x in xs]
                assert bool(all(vals))==(s in opt)
                if s in opt:assert vals==[tab[x][s] for x in xs]
    print(n,multi,len(tab)**multi,full_count,decrease)
# Check cases with witness savings separately after bounding allowed supports.
# n=4,5 with nonempty complement of >=2 require f<=0,1 respectively.
units=sum((1<<(n*(n-1)//2))*2**n*n+
          (1<<(m*n*(n-1)//2))*(2**n*(m+1)+20+(n+1)*(n-1)*m)
          for n,m in ((3,1),(4,2),(5,1)))
assert units<=750000,units
for n,m in ((3,1),(4,2),(5,1)):check(n,m)
print("units",units)
