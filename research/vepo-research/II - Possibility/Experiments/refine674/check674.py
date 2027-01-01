from refine674 import *
from preference_cores import simplify_units
def load():
    for line in Path(__file__).with_name("main.log").read_text().splitlines():
        if line.startswith("data "):
            p,j,R,G,docs=json.loads(line[5:])
            yield (tuple(p),j),(set(R),set(map(tuple,G)),[(set(s),w) for s,w in docs])
def test(key,x,doc,previous,K):
    R,G,docs=doc
    _,old,_=previous
    w=Work()
    fixed,rows=simplify_units(sorted(old),w)
    rows=set(tuple(sorted(r)) for r in rows)
    unknown=0
    for r in sorted(G):
        r=set(r)
        if TRUE in r or any(t in fixed or -t in r for t in r):continue
        if tuple(sorted(t for t in r if -t not in fixed and t!=-TRUE)) in rows:continue
        if simplify_units(sorted(old|{(-t,) for t in r}),w) is not None:unknown+=1
    free,ids=docs[1]
    assert free=={i for i,b in ids} and free.isdisjoint(R)
    for i,b in ids:
        q=K[b][2:4]
        v=truth(x,free,q)
        assert v and len(v)==1 and set(map(abs,v))=={i}
    print("proof",key,len(free),unknown,dict(w))
if __name__=='__main__':
    new=dict(load())
    prev=dict(known())
    groups=dict(records())
    for p,j,V,B,T,D,x,r in samples():
        if (p,j) in new:test((p,j),x,new[p,j],prev[p,j],groups[p])
