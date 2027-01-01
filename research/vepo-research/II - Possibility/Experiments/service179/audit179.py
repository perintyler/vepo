from pathlib import Path
import json,sys
from source import fetch
import query_packets as tool
from joint178 import merged,pairs,signed,Limits
E=Path(__file__).resolve().parent
refs=json.loads((E/'query_triples.json').read_bytes())
caches=[(json.loads((E.parent/k/'sources.json').read_bytes()),p) for k,p in zip(['obligations11','search14','history118','midpoint174'],sys.argv[1:5],strict=True)]
def read(ref):
    for ix,p in caches:
        if ref in ix:return fetch(ix,p,ref)
    raise KeyError(ref)
def audit():
    for t,n,A,B in pairs():
        stats=tool.Budget()
        f=[read(r) for r in refs[t]]
        triple=tool.compile_packets(f,stats)
        assert n==len(triple[0])
        for table,old in zip(triple[1],[A,B],strict=True):
            assert sorted(table)==sorted((v,a) for v,a,b in old)
        ans=tool.plan(triple,refs[t],stats,limit=1024,all_ranks=True)
        x,y,allbest,d,w=merged(n,A,B)
        assert ans['curve']==[(64+2*i+v,c) for i,(v,c,m) in enumerate(allbest)]
        (lo,_),(hi,_)=signed(A,B,Limits())
        assert ans['worst_fixed']==[hi,-lo]
        for i,(v,c,m) in enumerate(allbest):
            if i in {1,n//2,n}:
                check=tool.serve(triple,refs[t],m,stats)
                assert min(check['prices'])==64+2*i+v
        which=ans['rank']
        assert ans['answer']['names']==[z.decode() for i,z in enumerate(triple[0]) if allbest[which][2]>>i&1]
        named=tool.plan(triple,refs[t],stats,names=ans['answer']['names'])
        assert named['answer']==ans['answer']
        print(t,n,ans['packets'],which,ans['minimum'],ans['distinct'],ans['answer']['reached'],ans['worst_fixed'],flush=True)
if sys.argv[5:]==['audit']:audit()
else:
    tool.read_snapshot=read
    tool.main(sys.argv[5:])
