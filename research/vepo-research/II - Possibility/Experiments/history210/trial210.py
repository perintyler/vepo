from transform210 import *
from trial174 import triples174
from pathlib import Path
import sys,json

def inputs(args):
    saved={s[:3]:json.loads(s[4:])for s in (Path(__file__).parent.parent/'prepare209'/'revised.log').read_text().splitlines() if s[:3].isdigit()}
    for t,refs,data in triples174(args):
        old,new,target=[{p:v for p,v in files.items() if v}for files in data]
        g=Groups.compile(old,new)
        cert=Preparation(g).certificate()
        assert cert['mask']==saved[t]['mask']
        assert cert['certified']
        yield t,refs,g,cert,old,new,target

def residual(g,y,old,new,target):
    raw=sum(g.units[b.bit_length()-1] for b in bits(y))
    assert all(any(bool(raw & (1<<(abs(i)-1)))==(i>0) for i in clause) for clause in g.clauses)
    out=dict(old)
    for b in bits(raw):
        p=g.paths[b.bit_length()-1]
        if p in new:out[p]=new[p]
        else:out.pop(p,None)
    diff={p:target.get(p,b'') for p in out.keys()|target.keys() if out.get(p)!=target.get(p)}
    assert {p:v for p,v in (out|diff).items() if v}==target
    return len(diff),sum(map(len,diff.values()))

def price(g,old,new,target,S):
    allpaths=old.keys()|new.keys()|target.keys()
    add=sum(old.get(p)!=target.get(p) for p in allpaths-set(g.paths))
    free=sum(target.get(p) not in (old.get(p),new.get(p)) for p in allpaths)
    fees={1<<i:tuple(S*sum(target.get(g.paths[b.bit_length()-1])!=d.get(g.paths[b.bit_length()-1])for b in bits(m))for d in [old,new])for i,m in enumerate(g.units)}
    return fees,add,free

if __name__=='__main__':
    for t,refs,g,cert,old,new,target in inputs(sys.argv[1:]):
        S=len(g.ids)+1
        fees,add,free=price(g,old,new,target,S)
        weights={1<<i:m.bit_count()for i,m in enumerate(g.units)}
        w=Work()
        starts=[0,g.universe,cert['mask']]
        opt,results,counts,ops=run(g,fees,S,weights,starts,cert,w)
        after=[residual(g,y,old,new,target)for l,k,x,y,path in results]
        assert all(n==opt+add>=free for n,_ in after)
        print(t,json.dumps(dict(refs=refs,groups=S-1,free=free,before=[residual(g,x,old,new,target)for x in starts],after=after,plans=results,controls=counts,ops=ops,work=w)),flush=True)
