from solver193 import *
from random import Random
from guard188 import cases,sys
from state_navigator import Navigator,compile_sources
import json
rng=Random(193)
w=Work()
sw=Work()
for t,files in cases(sys.argv[1:]):
    q,stats=compile_sources(*files)
    nav=Navigator(q)
    idx,a=nav.index,q.a
    u=a.universe
    root=max(q.roots.values(),key=lambda r:(nav.essential(r).bit_count(),-r))
    readings=[]
    for x in (0,u):
        for j in range(17):
            y=(u^x) if not j else idx.select(u,rng.randrange(idx.size(u)))
            entry=[x,y]
            for B in (None,q.catalog,root):
                m=y|u if B is None else q.observe(y,B)[0]
                direct=((x^y)&union(frontier(a,y,m))).bit_count()
                start=w['residual']
                p=solve(a,x,y,m,w)
                c=solve(a,x,y,m,sw,True)
                assert len(p)<=len(c)<=direct
                for word in (p,c):
                    z=replay(a,x,word)
                    assert idx.down(z)==z and not (z^y)&m
                    if B is not None:assert q.observe(z,B)==(m,m&y)
                entry.append((m,direct,len(c),len(p),w['residual']-start,p))
            readings.append(entry)
    print('graph',t,json.dumps([list(a.pred.values()),root,readings],separators=(',',':')))
    def summary(i):
        rows=[entry[i] for entry in readings]
        return [sum(r[j] for r in rows) for j in (1,2,3,4)]+[sum(r[2]>r[3] for r in rows),max(r[2]-r[3] for r in rows),max(r[4] for r in rows)]
    print(t,*[summary(i) for i in (2,3,4)],dict(q.work),flush=True)
print('normal',w,'safe',sw)
