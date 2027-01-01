import ast,json,sys
from pathlib import Path
from guard188 import cases
from engine194 import inputs
from edit_routes import compile_sources,distribution,Work,shortest,replay
from collections import Counter
P=Path(__file__).resolve().parent.parent
truth={}
for l in (P/'square194'/'first.log').read_text().splitlines():
    if l.startswith('graph '):
        _,t,_,val=l.split()
        truth[t]={int(k):v for k,v in json.loads(val)[0].items()}
truth['021']=ast.literal_eval((P/'twins195'/'first.log').read_text().splitlines()[1][8:-1])
for (t,files),(label,p,rr) in zip(cases(sys.argv[1:]),inputs(),strict=True):
    assert label==t
    q,_=compile_sources(*files)
    g=q.a
    assert p==g.pred
    w=Work()
    counts,cut=distribution(p,w)
    assert counts==truth[t]
    root=max(q.roots.values(),key=lambda r:(sum(bool(u&r) for u in q.visible.values()),-r))
    paths=Counter()
    for x,y,*rows in rr:
        for batch,(m,d,s,k,n,prior) in zip([None,q.catalog,root],rows,strict=True):
            word=shortest(g,x,y,m,w)
            assert len(word)==k
            z=replay(g,x,word)
            raw=sum(g.units[j] for j in g.ids if z>>j&1)
            for row in g.clauses:
                w.charge("clauses",len(row))
                assert any(bool(raw&(1<<(abs(i)-1)))==(i>0) for i in row)
            if batch is not None:
                assert q.observe(y,batch)==(m,y&m)==q.observe(z,batch)
            else:assert y==z
            paths[k]+=1
    print(t,sum(counts.values()),max(counts),cut,sum(paths.values()),w,flush=True)
