from bound673 import *
V,f,d=inputs()
w=Meter()
fixed,_=simplify_units(sorted(f['G']),w)
print('unwitnessed',sum(not (set(r)&fixed) for r in f['A']-f['G']),len(f['A']-f['G']))
X={j:x for p,j,_,_,_,_,x,r in samples() if p==(16,0)}
for j in (7,9):
    x=X[j]
    row,pin,ids=block(x,f['A'],f['F'],d['maps'],w)
    for mask in range(1,1<<len(ids)):
        keep=[i for k,i in enumerate(ids) if mask>>k&1]
        a=signed({i:d['maps'][i] for i in keep},labels(x,d['maps']))
        if simplify_units(sorted(a|f['F']),w) is None:
            print('conflict',j,[(i,d['maps'][i],i in labels(x,d['maps'])) for i in keep],sorted(a),row)
            break
    assert valid(x,a)
    g=f['A']|pin
    K=[(t,p,1) for t,p in d['maps'].items()]
    for i,(free,indices) in enumerate(cubes(x,g,K,d['callers'],w)):
        for r in g:
            assert any(-t in r or abs(t) not in free and holds(x,t) for t in r)
        if i:
            assert free=={v for v,b in indices}
            for v,b in indices:
                r=list(d[['physical','maps','callers'][i]].values())[b]
                assert v in set(map(abs,r)) and all(holds(x,t) and abs(t) not in free for t in r if abs(t)!=v)
                assert not (v in r and -v in r)
print('verified',dict(w))
