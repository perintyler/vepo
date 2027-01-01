from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from types import SimpleNamespace

from mixed_callers import choose
from order_blocks import Work
from residual_search import Infeasible

here=Path(__file__).parent
path=here.parent/'compose584/main.log'
assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
K,n,_,V,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
C=list(map(tuple,C))
L,N=[{j for j in H if t[j]} for t in R]
p=SimpleNamespace(chunks=K,a=SimpleNamespace(total=n,source=set(V),gates={}))
inv=SimpleNamespace(problem=p,clauses=C,older=L,newer=N)
rng=Random(614)
reward={j:10000*rng.randint(-10,10) for j in sorted(H)}
cases=[('base',{},[],[]),('old',{j:K[j][4] for j in L},[],[]),
       ('new',{j:K[j][4] for j in N},[],[]),('mixed',reward,[],[]),
       ('forced',{},[199,1286],[1601]),('allold',{},L,[]),('allnew',{},N,[]),
       ('fail',{},[199,243,924,1286,1601],[])]
expected={row[1]:row for row in map(str.split,(here.parent/'physical615/suite.log').read_text().splitlines()) if row[0]=='ok'}
for name,w,on,off in cases:
    work=Work()
    try:value,raw,x,actual=choose(inv,w,on,off,work=work)
    except Infeasible:
        assert name=='fail'
        print('infeasible',name)
        continue
    _,_,v,r,h=expected[name]
    assert value==Fraction(int(v),n) and raw==int(r)
    assert hex(sum(1<<j for j,b in x.items() if b))==h
    print('verified',name,len(actual),work['nodes'],work['expanded'])
    if name=='mixed':
        out=json.loads((here/'stage.log').read_bytes())
        assert raw==out['numerator'] and str(value)==out['objective'] and sorted(actual)==out['retained']
        assert out['selected']['formatter']['recursive'] and out['selected']['formatter']['batch']
