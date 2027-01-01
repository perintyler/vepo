from z import Counter
from count import Solver,order,bits,scope,read
from real import triples,compile_family,direct,lines
from alignment import Budget,distance
from pathlib import Path
import sys,json,hashlib
folder=Path(sys.argv[3])
model=json.loads((folder/'model.json').read_text())
keys=json.loads((folder/'keys.json').read_text())
labels=json.loads((folder/'labels.json').read_text())
assert len(keys)==len(labels)==322
acquired={(n,p,i):(flag,d) for (n,p,i,d),flag in zip(keys,labels)}
assert len(acquired)==322
for name,a,b,t in triples():
    case=model[name]
    members=dict(case['members'])
    rules=case['rules']
    terms=dict(case['terms'])
    paths=case['paths']
    expected=case['number']
    minval=case['base']
    assert len(paths)<512 and expected<=600
    seq,_=order(members,list(terms)+list(map(scope,rules)))
    old=Solver().solve(members,rules,terms,seq)
    assert old.poly[minval]==expected
    weights=Counter({m:v*512 for m,v in terms.items()})
    mixed=[]
    fixed=[]
    total=0
    for p,(mask,xs) in paths.items():
        labels={x:acquired[name,p,x][0] for x in xs}
        if len(set(labels.values()))==1:
            if labels[xs[0]]:
                fixed.append(p)
                weights[0]+=1
            continue
        mixed.append(p)
        keys=[v for v,ms in members.items() if ms&mask and len({bool(x&ms) for x in xs})>1]
        assert len(keys)<=10
        vals={}
        for x,flag in labels.items():
            local=sum(v for v in keys if x&members[v])
            assert local not in vals
            vals[local]=flag
        total+=1<<len(keys)
        assert total<=5000
        arr=[vals.get(sum(v for i,v in enumerate(keys) if j>>i&1),0) for j in range(1<<len(keys))]
        for i in range(len(keys)):
            for j in range(len(arr)):
                if j>>i&1: arr[j]-=arr[j^(1<<i)]
        for j,c in enumerate(arr):
            if c: weights[sum(v for i,v in enumerate(keys) if j>>i&1)]+=c
    assert len(mixed)<=32
    seq,data=order(members,list(weights)+list(map(scope,rules)))
    solver=Solver()
    z=solver.solve(members,rules,weights,seq)
    hist={v-512*minval:n for v,n in z.poly.items()}
    assert sum(hist.values())==expected and min(hist)>=0 and max(hist)<=len(paths)
    print(name,'errors',sorted(hist.items()),'fixed',len(fixed),'mixed',mixed,'width',data,'extra',total,solver.work,flush=True)
    print('fixed_paths',fixed)
    def error(k): return sum(acquired[name,p,k&mask][0] for p,(mask,xs) in paths.items())
    assert hist==Counter(error(read(old,minval,i)) for i in range(expected))
    k=read(z,min(z.poly),0)
    assert error(k)==min(hist)
    f=compile_family(a,b)
    out=f.materialize(k)
    assert direct(a,b)(out)
    budget=Budget()
    assert sum(distance(lines(out.get(p,b'')),lines(t.get(p,b'')),budget) for p in sorted(out.keys()|t.keys()))==minval
    for p,(mask,xs) in paths.items():
        assert hashlib.sha256(out.get(p,b'')).hexdigest()==acquired[name,p,k&mask][1]
    print('winner',name,hex(k),len(paths)*expected,budget)
