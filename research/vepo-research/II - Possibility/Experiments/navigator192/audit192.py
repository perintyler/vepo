from pathlib import Path
import sys,json
from random import Random
import state_navigator as api
import future_queries
from unittest.mock import patch
from products import bits
from guard188 import cases,kernels
from upper191 import prior
E=Path(__file__).resolve().parent.parent
def entries(name):return {l.split()[0]:l.split() for l in (E/name/'first.log').read_text().splitlines()}
def run(args):
    original=future_queries.observe
    saved=entries('tag189')
    rng=Random(19201)
    for (t,files),(tag,roots,A),(code,expected) in zip(cases(args),kernels(),prior(),strict=True):
        assert t==tag==code
        tables=[]
        def retain(*args):
            ids,rows=original(*args)
            tables.append(rows)
            return ids,rows
        with patch.object(future_queries,'observe',retain):
            q,stats=api.compile_sources(*files)
        assert list(q.roots.values())==roots
        assert [(q.visible[b],q.always[b]) for b in q.a.pred]==[tuple(e[:2]) for e in A]
        nav=api.Navigator(q)
        report=nav.summary()
        assert report['worst_range']==[expected,expected]
        assert [report[k] for k in ('conditional_groups','shared_values','future','legal')]==[int(saved[t][j]) for j in (1,2,4,5)]
        a=q.a
        group={a.paths[b.bit_length()-1]:1<<i for i,m in enumerate(a.units) for b in bits(m)}
        def oracle(x,B):
            # Traverse path records directly, independently of the compressed graph.
            seen=read=0
            while B:
                j=B&-B
                seen|=j
                B^=j
                for p,r in tables[0][j].items():
                    q.work.charge('oracle',1)
                    if r[0]!=r[-1]:read|=group[p]
                    B|=r[-1 if x&group.get(p,0) else 0][1]&~seen
            return read,x&read
        changes=api.union(q.visible[b]^q.always[b] for b in q.a.pred)
        chosen=changes&-changes if changes else roots[0]
        for B in [chosen,api.union(rng.sample(roots,10)),q.catalog,0]:
            x=nav.index.select(a.universe,rng.randrange(report['legal']))
            sessions=[api.Session(nav,B,flag) for flag in [False,True]]
            caches=[s.capture(x) for s in sessions]
            for i in range(8):
                action=rng.choice([-1,1])*rng.randint(1,len(a.ids))
                caches=[s.advance(c,action) for s,c in zip(sessions,caches)]
                b=1<<(abs(action)-1)
                x=(x|a.pred[b]|b) if action>0 else x&~(a.succ[b]|b)
                raw=api.union(a.units[j.bit_length()-1] for j in bits(x))
                assert all(any(bool(raw&(1<<(abs(k)-1)))==(k>0) for k in clause) for clause in a.clauses)
                truth=oracle(x,B)
                assert all(c[:2]==truth and c==s.capture(x) for c,s in zip(caches,sessions))
        print(t,report,q.work,flush=True)
if __name__=='__main__':run(sys.argv[1:])
