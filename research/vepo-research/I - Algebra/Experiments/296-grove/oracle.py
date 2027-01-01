from canopy import profile,size
from grove import profile3,options,two,price,_partition,_positive
from pilot import trees
def strip(t):
    return tuple(sorted(strip(x) for x in t[1]))
total=pairs=0
for n in range(1,10):
    for t in trees(n):
        tree=strip(t)
        stats=[]
        result=profile3(tree,stats)
        pairs+=sum(a*b for a,b,c in stats)
        total+=1
        assert result==profile(tree,3),(tree,result,profile(tree,3))
    caches=[m.cache_info().currsize for m in (price,two,options,_partition,_positive)]
    assert sum(caches)<1000000 and pairs<2000000
    print(n,total,pairs,caches)
