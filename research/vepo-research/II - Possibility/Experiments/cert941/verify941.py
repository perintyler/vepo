from nearest_reduce import Propagation
from logic914 import Models
from effect_spectrum import Budget
from route_components import closure
from image_front import signed
from repair_rules import valid,labels,toggle
from itertools import product
from pathlib import Path
import json
E=Path(__file__).parent
def sign(i,x):return i if x[i] else -i
def eq(x,y):return {(-x,y),(-y,x)}

def prove(a,b,F,obs):
    V=set(a)
    n=max(V)
    w=Budget()
    w.charge('live',128)
    donors=[F|signed(obs,labels(z,obs)) for z in [a,b]]
    pins=[closure(c,V,w)[2] for c in donors]
    opposed={abs(t) for t in pins[0] if -t in pins[1]}
    assert opposed=={i for i in a if a[i]!=b[i]} and len(opposed)==586
    edge=json.loads((E.parent/'span939/main.log').read_text().splitlines()[-1])
    B=set(edge['ids'])
    assert len(B)==43 and B<=opposed
    M=Models(V,F,[a,b],w)
    for j in B-{156}:
        assert 156 in B
        for t in (-1,1):
            assert M.find({t*sign(156,a),-t*sign(j,a)}) is None
            w.charge('ties',1)
    def rows(C,k):
        return {tuple((k*n+abs(i))*(1 if i>0 else -1) for i in row) for row in C}
    pair=F|rows(F,1)|{(sign(i,a),) for i in B}|rows({(sign(i,b),) for i in B},1)
    conflicts=[(801,887),(61,137),(1246,1297)]
    assert len(B.union(*conflicts))==49 and set().union(*conflicts)<=V
    for i,j in conflicts:
        assert Propagation(pair|eq(i,n+i)|eq(j,n+j),w).propagate([]) is None
    report=json.loads((E.parent/'extend940/main.log').read_text().splitlines()[-1])
    cases=report['cases']
    assert len(cases)==8 and {tuple(q['extra']) for q in cases}==set(product(*conflicts))
    endpoints=set()
    for side in [1,2]:
        endpoints|=rows(donors[side-1]|{(t,) for t in pins[side-1]},side)
    def bill(j,D):
        i=(j-1)%n+1
        side=(j-i)//n
        assert i in V and side in [1,2]
        if i in opposed:
            assert i in D
            return {(sign(i,a),)}
        return eq(j,-i if side==2 and i in D else i)
    optima=[]
    logs=[]
    for q in cases:
        D=B|set(q['extra'])
        G=F|endpoints|{(sign(i,a),) for i in B}
        G|={tuple(-t if abs(t) in D else t for t in c) for c in F}
        if q.get('impossible'):
            assert Propagation(G,w).propagate([]) is None
            continue
        seen=set()
        for core in q['cores']:
            assert core and not seen.intersection(core)
            seen.update(core)
            H=G.union(*(bill(j,D) for j in core))
            assert Propagation(H,w).propagate([]) is None
        lower=586+len(D-opposed)+len(q['cores'])
        assert lower==q['floor']
        s,=[s for s in q['tries'] if 'steps' in s]
        x,y=[{i:i in ids for i in V} for ids in [s['start'],s['end']]]
        assert valid(x,donors[0]) and valid(y,donors[1])
        assert labels(x,obs)==labels(a,obs) and labels(y,obs)==labels(b,obs)
        steps=s['steps']
        assert len(steps)==(lower+45)//46 and sum(map(len,steps))==lower
        u=x
        at=None
        for k,step in enumerate(steps):
            h=set(step)
            assert 0<len(step)==len(h)<=46 and h<=V
            if h&B:
                assert h==D and at is None
                assert all(u[i]==a[i] for i in B)
                at=k
            v=toggle(u,h)
            assert sum(u[i]!=v[i] for i in V)==len(h)
            w.charge('valid',len(V)+sum(map(len,F)))
            assert valid(v,F)
            u=v
        assert u==y and at is not None
        optima.append(lower)
        logs.append((lower,x,y,steps,at))
    assert sorted(optima)==[590,591]
    print(json.dumps(dict(work=w,prices=optima),sort_keys=True),flush=True)
    return logs
