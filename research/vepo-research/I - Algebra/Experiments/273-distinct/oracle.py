from random import Random
from collections import Counter
from distinct import distinct
from residual import compile_routes
from test_distinct import diamonds
rng=Random(273)
checks=ambiguous=0
for _ in range(256):
    m={(i,j):rng.randrange(8) for j in range(1,7) for i in range(j) if i+1==j or rng.random()<.5}
    machine=compile_routes(m,m,8)
    for tolls in (dict.fromkeys(m,0),{e:rng.randint(-2,2) for e in m}):
        costs={}
        def visit(path,c):
            global checks
            if path[-1]==6:
                checks+=1
                assert checks<=2000000
                costs[path]=c
            for e,z in m.items():
                if path[-1]==e[0]:
                    extra=sum((z&m[f]).bit_count() for f in zip(path,path[1:]))
                    visit(path+(e[1],),c+extra+tolls[e])
        visit((0,),0)
        rows=sorted(x for x,c in costs.items() if c==min(costs.values()))
        opt=distinct(machine,tolls)
        assert opt.cost==min(costs.values()) and opt.runs>=opt.size
        assert [opt.select(i) for i in range(opt.size)]==rows
        ambiguous+=opt.runs>opt.size
        for v,n in Counter(a for a,_ in opt.arcs).items():
            languages={}
            for p in rows:
                if v in p:
                    i=p.index(v)
                    languages.setdefault(p[:i+1],set()).add(p[i+1:])
            assert n==len(set(map(frozenset,languages.values())))
print(checks,ambiguous)
for k in range(1,9):
    m=diamonds(k)
    machine=compile_routes(m,m,k)
    opt=distinct(machine)
    width=sum(v==3*k for v,i in opt.arcs)
    assert width==2**k-1 and opt.size==k*2**(k-1)
    print(k,max(map(len,machine.states.values())),width,opt.size,opt.runs)
