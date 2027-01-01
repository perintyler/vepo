from itertools import product
from random import Random
from implicit import Paths,dot,recognize
from test_implicit import star
from stagger import factor
rng=Random(271)
stats={}
instances=pairs=accepted=0

def paths(g):
    todo=[(g.start,(0,)*len(next(iter(g.edges.values()))))]
    while todo:
        u,x=todo.pop()
        if u==g.stop:
            yield x
        for (p,q),y in g.edges.items():
            if u==p:
                todo.append((q,tuple(a+b for a,b in zip(x,y))))

def check(a,b):
    global pairs,instances,accepted
    instances+=1
    xs,ys=list(paths(a)),list(paths(b))
    pairs+=len(xs)*len(ys)
    assert pairs<=2000000 and instances<=2000
    terms=recognize(a,b,stats)
    assert stats['retained']<=2000000
    mat=[[dot(x,y) for y in ys] for x in xs]
    try:
        factor(mat)
    except ValueError:
        assert terms is None,mat
        return
    assert terms is not None,mat
    accepted+=1
    for x in xs:
        for y in ys:
            assert min(t.value(x,y) for t in terms)==dot(x,y)

identity=star([(1,0,0),(0,1,0),(0,0,1)])
for z in product((0,1),repeat=9):
    check(star([z[:3],z[3:6],z[6:]]),identity)
print(instances,pairs,accepted,stats)
for _ in range(200):
    def dag():
        return Paths(0,5,{(i,j):tuple(rng.randint(-2,2) for _ in range(3))
                for j in range(1,6) for i in range(j) if i+1==j or rng.random()<.35})
    check(dag(),dag())
print(instances,pairs,accepted,stats)
for _ in range(200):
    n=rng.randrange(3,9)
    x,y=[[rng.randint(-100,100) for _ in range(n)] for _ in range(2)]
    cols=star([tuple(int(i==j) for j in range(n)) for i in range(n)])
    rows=star([[min(i,j)+2*i-5*j for j in y] for i in x])
    check(rows,cols)
print(instances,pairs,accepted,stats)
