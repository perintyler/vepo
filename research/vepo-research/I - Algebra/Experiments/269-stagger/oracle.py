from itertools import product
from functools import cache
from stagger import factor


def partitions(n):
    if not n:
        yield ()
        return
    for blocks in partitions(n-1):
        for i,b in enumerate(blocks):
            yield blocks[:i]+(b+(n-1,),)+blocks[i+1:]
        yield blocks+((n-1,),)


probes=checks=matrices=0
for d in range(6):
    @cache
    def feasible(x,y):
        global probes
        probes+=1
        assert probes<=2000000
        for outputs in product(range(2),repeat=len(x)+len(y)):
            if all((1-outputs[i])*a+(1-outputs[len(x)+j])*b+d*outputs[i]*outputs[len(x)+j]==min(a+b,a,b,d)
                   for i,a in enumerate(x) for j,b in enumerate(y)):
                return True
        return False
    bound=(d+2)//2
    blocks=[b for b in partitions(d+1) if len(b)<=bound]
    sizes={(len(l),len(r)) for l in blocks for r in blocks
           if all(feasible(x,y) for x in l for y in r)}
    print(d,len(blocks),sorted(sizes))
    assert sizes==({(bound,bound)} if d<=1 or d%2==0 else set())
    prices=list(product(range(-1,3),repeat=3))
    for x,y in product(range(d+1),repeat=2):
        mat=[[min(i,j)+a-b for b,j in enumerate((d,y,0))] for a,i in enumerate((0,d,x))]
        l,r=factor(mat)
        matrices+=1
        assert (l.size(),r.size())==(bound,bound+int(d>1 and d%2==1))
        left=[l.offer(p) for p in prices]
        right=[r.offer(p) for p in prices]
        for a,u in zip(prices,left):
            for b,v in zip(prices,right):
                checks+=1
                assert checks<=2000000
                i,j=u.select(v.signal),v.select(u.signal)
                assert mat[i][j]+a[i]+b[j]==min(val+a[x]+b[y] for x,line in enumerate(mat) for y,val in enumerate(line))
print(probes,matrices,checks)
