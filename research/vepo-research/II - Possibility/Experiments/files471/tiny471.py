from files471 import *
L=Work()
data=[({"a"},{"b"}),({"b"},{"a"})]
f,C=discover(data,set(),L)
assert not f and union(f,C,0)==union(f,C,3)
assert all(union(f,C,x)!=union(f,C,x^b) for x in range(4) for b in (1,2))
rng=Random(471)
for _ in range(80):
    def s():return {i for i in range(20) if not rng.randrange(6)}
    data=[(s(),s()) for _ in range(7)]
    fixed=s()
    f,C=discover(data,fixed,L)
    outputs=[]
    for x in range(128):
        d=assemble(data,fixed,x)
        assert d==union(f,C,x)
        outputs.append(d)
    assert f==set.intersection(*outputs)
    assert all(s not in outputs[i] for s,(i,j) in C.items())
print(80*128,dict(L))
