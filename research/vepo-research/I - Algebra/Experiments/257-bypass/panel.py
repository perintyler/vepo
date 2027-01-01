from bypass import bypass
from guards import Plan,Guard,compile_edits,compose,apply,Leaf,put,delete
from progress import _bits
files=[b'x',b'y',b'z']
value=Leaf(0o100644,b'v'*20)
total=0
sizes=(1,2,3,4,8,16,24)
assert sum(n*(n+1) for n in sizes)<=1000
for n in sizes:
    g=bypass(n)
    state={-1:0}
    paths={-1:[Plan()]}
    for j,row in enumerate(g.parents):
        paths[j]=[]
        for i in row:
            m=g.masks[i,j]
            assert state.setdefault(j,state[i]^m)==state[i]^m
            plan=compile_edits([delete(files[x],value) if state[i]>>x&1 else put(files[x],value,Guard.ABSENT) for x in _bits(m)])
            for p in paths[i]:
                z=compose(p,plan)
                assert z is not None
                paths[j].append(z)
    expected=Plan(tuple(files))
    assert len(paths[j])==n*(n+1) and set(paths[j])=={expected}
    assert apply(expected,{b'untouched':value})=={b'untouched':value}
    assert all(apply(expected,{f:value}) is None for name in files for f in (name,name+b'/child'))
    total+=len(paths[j])
    print(n,len(paths[j]),len(set(paths[j])),flush=True)
print("total",total)
