from paths646 import *
from fixed635 import Work,terms
from source_space import Existential
from repair638 import guards
from repair_rules import synthesize
from types import SimpleNamespace
from visit_route import MODULE
from attachment_check import SOURCE
def check(case,doc,binary):
    r,s,old,new=case
    pair,V,C,E,D,M=doc
    assert pair==(r,s)
    G=guards()[pair]
    if not G:return
    a=Existential(old,new,Work())
    assert a.source|a.gates.keys()==set(V)
    K=[(*z,0) for z in terms(a)]
    assert all(list(K[j][2:4])==p for j,p in D.items())
    g=origins(SimpleNamespace(a=a,chunks=K,guards=G),binary)
    assert sorted(g)==G and all(len(L)==1 for L in g.values())
    t=Work()
    refs=defaultdict(set)
    for path,pos,r0,h,_,_ in K:
        for i in scope((r0,h)):refs[i].add(path)
    for path,stream in zip(a.atlas.paths,a.atlas.streams,strict=True):
        if SOURCE.fullmatch(path):
            for i,(sign,b) in enumerate(stream):
                if b and not b.endswith(b'\n') and i+1<len(stream):
                    assert all(a.atlas.rep[abs(t)]==a.atlas.rep[abs(sign)] and t*sign<0 for t,_ in stream[i+1:])
                if path.endswith('/pnpm/mod.rs'):
                    for m in MODULE.finditer(b):
                        if m[1]==b'platform':assert b[:m.start()].endswith(b'#[path = "linux.rs"]\n')
    for layer,F in enumerate([C,C+E]):
        proof=Work()
        P=synthesize(F,D,G,proof)
        hits={}
        for c,action in P:
            if not action:continue
            assert all(-u not in row for row in G for u in action)
            assert all(refs[abs(u)]==g[c] for u in action)
            hits[c]=next(iter(g[c]))
        print('proved',pair,layer,len(set(hits.values())),P,dict(proof))
    print('chunks',json.dumps([pair,K],separators=(',',':')))
if __name__=='__main__':
    with reader() as binary:
        for case,doc in zip(cases(),formulas(),strict=True):check(case,doc,binary)
