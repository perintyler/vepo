from concert import Concert
from fixtures import fixtures
from itertools import product
from copy import deepcopy
from pooled import project
def val(x):return list([x[0],x[1].hex()]) if x else None
def dag(d):
    return [[a,b,[[p.hex(),val(x),val(y)] for p,x,y in row]] for (a,b),row in sorted(d.items())]
def examples():
    return [dag(d) for d in fixtures()]
if __name__=='__main__':
    raw=fixtures()
    programs=examples()
    plan=Concert(programs)
    print(len(raw),sum(map(len,raw)),project(plan.front))
    cat=plan.catalog()
    bad=[]
    for i in range(6):
        for j in range(5):
            test=deepcopy(cat)
            rows=test[i][1]
            if j==0:test[i][0]=[]
            elif j==1:rows.append(rows[0])
            elif j==2:rows[0][0][0]-=1
            elif j==3:rows.pop()
            else:rows[0][1].append('cd')
            try:Concert(programs,test)
            except ValueError:bad.append((i,j))
    assert len(bad)==30
    for _,r in cat:r.reverse()
    again=Concert(programs,cat)
    tip={}
    names=[]
    for g in raw:
        p,_,x=g[max(g)][0]
        names.append(p)
        if x:tip[p.hex()]=val(x)
    tests=0
    for scenario in product(range(4),repeat=6):
        files={}
        for p,k in zip(names,scenario):
            if k:files[[p,p.split(b'/')[0],p+b'/below',p.split(b'/')[0]+b'/spare'][k].hex()]=[0o120000,'61']
        ok=not any(k in [1,2] for k in scenario)
        host=[list(x) for x in files.items()]
        out=again.run(host)
        assert out['accepted']==ok
        assert (dict(out['tree'])==files|tip if ok else out['tree'] is None and 'write' not in out['work'])
        tests+=1
    print(len(bad),tests)
