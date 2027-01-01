import factor195 as f
from factor195 import *
from guard188 import cases,sys
from edit_routes import shortest,replay,Groups,Ideals
from pathlib import Path
import ast
t,p,_=next(inputs())
name,files=next(cases(sys.argv[1:]))
g=Groups.compile(*files)
assert name==t and g.pred==p
n,total,k,z,opt,old,new,worst=ast.literal_eval(Path(__file__).with_name("second.log").read_text().split(" Work")[0])
idx=Ideals(g,W)
h=1<<75
*branches,iso=parts(p,h)
print('rank',idx.rank(g.universe,z),'selected',z.bit_count(),'files',len(g.paths))
for source,y in [(z,opt),(0,old),(g.universe,new)]:
    def condition(d,roots,flag,branch):
        cur=Counter({(False,tuple(roots)):1})
        for i,b in enumerate(d.order):
            following=Counter()
            for (v,refs),num in cur.items():
                W.charge("fixed",2)
                for a in range(2):
                    value=tuple(plus(d.edges[t][a+2*int(bool(source&b) and not (branch and j))],c)
                            if d.var[t]==i else (c,t) for j,(c,t) in enumerate(refs))
                    if INF not in value:following[v or bool(a and flag&b),value]+=num
            cur=following
        return {(bool(source&flag),v,tuple(c for c,t in refs)):num for (v,refs),num in cur.items()}
    f.joint=condition
    hist,dist,stats=f.factor(p,h)
    assert sum(hist.values())==n<<iso.bit_count()
    assert sum(i*v for i,v in hist.items())==y<<iso.bit_count()
    print(source,y,stats)
    raw=sum(g.units[i] for i in g.ids if source>>i&1)
    assert all(any(bool(raw&(1<<(abs(i)-1)))==(i>0) for i in clause) for clause in g.clauses)
    if source==z:
        for target in (0,g.universe):
            path=shortest(g,z,target,g.universe,W)
            assert len(path)==dist(z,target) and replay(g,z,path)==target
            print(target,len(path),path)
print(W)
