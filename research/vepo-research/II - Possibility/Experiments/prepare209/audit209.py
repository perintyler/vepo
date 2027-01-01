from guard188 import cases
from prepare_base import *
from engine194 import inputs
from modules202 import spec,files as create
from pathlib import Path
import sys,re
folder=Path(__file__).parent.parent
results={'021':(6,364,818183314416305715712)}
def data(name):return (folder/name).read_text().splitlines()
for line in data('robust200/first.log'):
    if not line[0].isdigit():continue
    n,r,k=map(int,line[5:].split(', ')[:3])
    v=next(x for x in data('median198/second.log') if x.startswith(line[:3]))
    results[line[:3]]=r//n,k,int(v[5:].split(', ')[4])
for (t,sources),(tag,p,_) in zip(cases(sys.argv[1:]),inputs(),strict=True):
    assert t==tag
    g=Groups.compile(*sources)
    assert p==g.pred
    a=Preparation(g)
    result=a.certificate()
    r,k,v=results[t]
    z=result['mask']
    assert result['certified'] and result['regret']==[str(r)]*2
    assert result['optimal_count']==k
    assert Fraction(result['uniform_lower'])<=v<=result['direct_sum']-result['guaranteed_saving']
    assert a.index.select(g.universe,result['start'])==z
    for path in ('older','newer'):
        x=z
        for j in [0]+result[path]:
            if j:x=replay(g,x,[j])
            bits0=sum(g.units[i]for i in g.ids if x>>i&1)
            assert all(any(bool(bits0&(1<<(abs(j)-1)))==(j>0)for j in clause)for clause in g.clauses)
    print(t,json.dumps(result,sort_keys=True),flush=True)
result=Preparation(Groups.compile(*create(spec(225,2,False)[0]))).certificate()
assert not result['certified'] and result['optimal_count'] is None
print("bridge",result["regret"])
