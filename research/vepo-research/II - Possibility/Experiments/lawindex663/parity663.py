import sys
from audit662 import trials,readresults
import law_projection,law_index
from pathlib import Path
from caller_projection import Projection
from repair_rules import labels
from order_blocks import Work
if '--saved' in sys.argv:
    for m in [law_projection,law_index]:assert Path(m.__file__).parent==Path.cwd()/'research/possibility'
answers=readresults()
for p,V,B,T,D in trials():
    a=law_index.LawIndex(V,B,T,D)
    assert {frozenset(a.options[i] for i in c) for c in a.cuts}==answers[p]
    m=a.optimum([1]*len(a.options))
    z=m.select(m.count-1)
    assert m.rank(z)==m.count-1
    assert a.select(a.rank(z))==z
    print(p,len(a.cuts),len(a.free),m.cost,m.count,a.count>>len(a.free),dict(a.work),dict(a.projection.work),dict(a.projection.resolution))
    reduced=Projection(V,sorted(B|{a.options[i] for i in z}),D)
    request=set()
    for j in sorted(D):
        s={reduced.group[k] for k in request|{j}}
        if not any(s.issuperset(e) for e in reduced.edges):request.add(j)
    x=reduced.witness(request,Work())
    y=a.lift(z,x)
    assert labels(y,D)==request
    print('lift',p,len(request),sum(x[i]!=y[i] for i in x))
