from itertools import product
from functools import cache
charge=0
def tick(t):
    global charge
    charge+=t
    assert charge<450000
def layout(d,h,post=False):
    g=[]
    def add(extra=()):
        i=len(g)
        g.append(({i-1:1} if i else {})|dict.fromkeys(extra,0))
        return i
    def build(t):
        if not t:return add()
        if post:
            left=build(t-1)
            build(t-1)
            return add([left])
        r=add()
        ends=[]
        for a in range(d):
            if a:add([r]+ends[:-1])
            ends.append(build(t-1))
        return add(ends[:-1])
    build(h)
    return g
def height(g):
    @cache
    def long(j,ones,zeros):
        p=g[j]
        tick(len(p)+1)
        need=sum(1<<i for i in p if p[i])
        neg=sum(1<<i for i in p if not p[i])
        if not p or need&zeros or neg&ones:
            return 1
        return 1+max(long(i,(ones|need)&((1<<i)-1),(zeros|neg)&((1<<i)-1)) for i in p)
    return max(long(j,0,0) for j in range(len(g)))
def stats(g,x):
    work=[]
    graph=[]
    for p in g:
        tick(len(p)+1)
        mismatch=[i for i,b in p.items() if x[i]!=b]
        delay=min((work[i] for i in mismatch),default=None)
        work.append(1+(delay if mismatch else max((work[i] for i in p),default=0)))
        graph.append(1+(0 if mismatch else max((graph[i] for i in p),default=0)))
    return max(work),max(graph)
def listtime(g,x,m):
    left=set(range(len(g)))
    rounds=0
    while left:
        tick(len(left))
        ready=[i for i in sorted(left,reverse=True) if not (left&set(g[i]))
               or any(j not in left and x[j]!=b for j,b in g[i].items())]
        assert ready
        left.difference_update(ready[:m])
        rounds+=1
    return rounds
for d in range(2,6):
    for h in range(1,7):
        g=layout(d,h)
        n=len(g)
        if n>600:break
        assert max(map(len,g))==d
        H=height(g)
        assert H==4*h-1 and stats(g,[0]*n)==(n,1)
        if n<=10:
            assert H==max(stats(g,x)[1] for x in product((0,1),repeat=n))
        print('tree',d,h,n,H)
for h in range(1,9):
    g=layout(2,h,True)
    print('post',h,len(g),height(g))
# Independent jobs in two chains with different durations of information dependencies.
g=layout(2,1)+[{}, {5:0},{6:1,2:0}]
for x in product((0,1),repeat=len(g)):
    t,c=stats(g,x)
    for m in [1,2,3,len(g)]:
        a=listtime(g,x,m)
        assert t<=a and m*a<=len(g)+(m-1)*t
print('charged',charge)
