from fixed635 import cases,Path,sha256,json
from source_space import SourceSpace,shapes
from repair_sources import compile_problem,changed
from source_laws import Grounded
from rust_observations import reader
from repair_rules import scope,labels,apply,valid
from formula636 import formulas
from order_blocks import Work
from attached_rules import TRUE
from donor_response import labels as chunkmask
from collections import defaultdict
from discover_callers import Inventory
from repair_relation import Repairs
def native():
    data=(Path(__file__).parent.parent/'rescue645/native.log').read_bytes()
    assert sha256(data).hexdigest()=='257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc'
    return json.loads(data)
def origins(p,binary):
    streams=dict(zip(p.a.atlas.paths,p.a.atlas.streams))
    buffers=[streams[path][t][1] for path,t,*_ in p.chunks]
    codes=shapes(binary,buffers,Work())
    result=defaultdict(set)
    prior=defaultdict(list)
    for j,(path,t,r,g,*_) in enumerate(p.chunks):
        if codes[j]&1:
            for h in prior[path]:
                c={-r,-g,-h}-{-TRUE}
                if TRUE not in c and all(-i not in c for i in c):result[tuple(sorted(c))].add(path)
        if codes[j]&2:prior[path].append(g)
    assert sorted(result)==p.guards
    return result
def inspect(p,inv,G,binary,pair,layer):
    solver=compile_problem(p,inv)
    K=p.chunks
    for c,P in solver.program:
        print('paths',pair,layer,c,P,sorted(G[c]))
        for l in sorted(scope(P)|scope(c)):
            support=[(j,t,r,g,b) for j,(path,t,r,g,b,_) in enumerate(K) if l in scope((r,g))]
            print("uses",l,len(support),sorted(set(K[j][0] for j,*_ in support)),support[:9])
    if pair!=(16,0) or layer!=1:return
    doc=native()
    x={i:i in doc['active'] for i in solver.variables}
    z=solver.fallback(x)
    old,b=p.audit(inv,x,True)
    assert b['image']==doc['source']['image']
    for name,y in [('nearest',solver.check(x,solver.nearest(x)[0])),('fallback',z)]:
        files,result=p.audit(inv,y)
        steps=sorted(i for i in y if y[i]!=x[i])
        affected=changed(old,files)
        a0=chunkmask(K,x);a1=chunkmask(K,y)
        changed_chunks=[j for j in range(len(K)) if a0[j]!=a1[j]]
        assert set(affected)=={K[j][0] for j in changed_chunks}
        print('image',name,result,steps,len(affected),len(changed_chunks),sum(K[j][4] for j in changed_chunks))
        print('delta',[(path,len(old.get(path,b'')),len(files.get(path,b''))) for path in affected])
        if name=='nearest':assert result['image']==doc[name]['image']
if __name__=='__main__':
    with reader() as binary:
        for (r,s,old,new),(pair,V,C,E,D,M) in zip(cases(),formulas(),strict=True):
            if r!=16:continue
            p=SourceSpace(old,new,binary)
            G=origins(p,binary)
            assert pair==(r,s)
            for layer,inv in enumerate([Inventory(p),Grounded(p,binary)]):
                assert list(map(tuple,inv.clauses))==(C+E if layer else C)
                assert D=={j:list(p.chunks[j][2:4]) for j in inv.older|inv.newer}
                inspect(p,inv,G,binary,pair,layer)
