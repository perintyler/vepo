from count213 import *
from closure import _cut
rng=Random(213)
for t,ids,files in allcases(sys.argv[1:]):
    w=Work()
    g,paths,n,R,verify,stats=build(files,w)
    assert next(r for tag,k,r in graphs()if tag==t and n==k)==list(map(list,R))
    O,E=vertices(R,w)
    f=cover(O,E,w)
    flow=Flow()
    U=(1<<n)-1
    rules=[(-b.bit_length(),j.bit_length())for b,row in g.pred.items()for j in bits(row)]
    for m in [0,U]+[1<<rng.randrange(n)for _ in range(6)]+[sum(1<<i for i in rng.sample(range(n),10))for _ in range(6)]+[rng.getrandbits(n)for _ in range(6)]:
        gains=[0]*len(g.ids)
        for a,b,c,y,z in R:
            if y:gains[y.bit_length()-1]+=c*(int(bool(a&m))-int(bool(b&m)))
        v,x,*_=_cut(gains,rules,0,0,flow)
        raw=sum(g.units[b.bit_length()-1]for b in bits(x))
        assert all(any(bool(raw&(1<<(abs(j)-1)))==(j>0)for j in cl)for cl in g.clauses)
        arms=[2 if (b if x&y else a)&m else int(bool(y&x)) for a,b,c,y,_ in R]
        verify(m,arms)
        paid=sum(r[2] for r,j in zip(R,arms)if j==2)
        free=sum(c for a,b,c,*_ in R if a&m and b&m)
        assert paid==sum(c for a,b,c,*_ in R if a&m)-v==free+f(activated(O,m))
    f.cache_clear()
    terms=[(c,a,b)for a,b,c,*_ in R]
    independent=polynomial(n,terms)
    print(t,n,independent[1],independent[10],sum(independent),flow.arc_visits,w,flush=True)
