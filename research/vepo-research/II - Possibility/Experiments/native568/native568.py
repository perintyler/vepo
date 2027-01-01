from engine568 import *
from fan558 import build
from budget_window import Window
import json
p,(_,r)=build()
w=Window(r)
V=p.a.source|p.a.gates.keys()
file=Path(__file__).parent.parent/'pareto565/main.log'
assert sha256(file.read_bytes()).hexdigest()=='0e2b30a5508911ecff466565b257e3e420b7eb2f74914ad2ed592394d0777eef'
for row in file.read_text().splitlines():
    if not row.startswith('json '):continue
    k,h,u,n,y=json.loads(row[5:])
    if k not in (820,33298):continue
    limit=w.low+k
    winner={i:t^bool(y>>i&1) for i,t in w.x.items()}
    score=w.loss+u//w.scale
    assert u%w.scale==0
    for tag,mode,fix,cap in [('fixed','feasible',winner,w.low+h),('reject','feasible',winner,w.low+h-1),('direct','opt',None,limit),('reduced','opt',w.fixed,limit)]:
        status,result=run(str(limit)+tag,V,p.clauses,p.chunks,p.a.total,r.target,cap,mode,fix)
        if tag=='fixed':assert status=='sat' and result[0]==score
        elif tag=='reject':assert status=='unsat'
        elif result:
            print('gap',(result[0]-score)/p.a.total)
            assert result[0]>=score and (status!='sat' or result[0]==score)
        else:assert status=='unknown'
