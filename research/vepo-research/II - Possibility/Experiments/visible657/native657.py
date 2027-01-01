from signal657 import *
from fixed635 import cases
from source_space import SourceSpace,shapes
from source_laws import Grounded
from discover_callers import Inventory
from rust_observations import reader
from call_inventory import reparse
from attached_inverse import lift,observe
from attached_ordinal import fingerprint

def inspect(p,V,B,T,G,D,K,plan,old,new,binary):
    q=SourceSpace(old,new,binary)
    assert set(V)==q.a.source|q.a.gates.keys()
    assert G==q.guards and K==[(path,(r,g),n) for path,t,r,g,n,_ in q.chunks]
    inv=Inventory(q)
    full=Grounded(q,binary)
    assert set(map(tuple,inv.clauses))<=B and set(map(tuple,full.clauses))==B|T
    assert set(D)==inv.older|inv.newer
    assert all(tuple(D[j])==K[j][1] for j in D)
    streams=dict(zip(q.a.atlas.paths,q.a.atlas.streams))
    h=Work()
    def check(z,faulty=False):
        w=Work()
        assert valid(z,B)
        a=q.a
        complete=lift(a.atlas,{i:z[i] for i in a.source},a.archive)
        files=observe(a.atlas.paths,a.atlas.materialize(complete),w)
        expected=defaultdict(list)
        for path,t,r,g,n,_ in q.chunks:
            if holds(z,r) and holds(z,g):
                expected[path].append(streams[path][t][1])
        assert files=={p:b''.join(blobs) for p,blobs in expected.items()}
        paths=sorted(files)
        codes=shapes(binary,[files[p] for p in paths],h)
        failed=[path for path,c in zip(paths,codes) if c<0]
        assert bool(failed)==faulty
        if not faulty:
            q.screen.verify(files,z,w)
            reparse(files,inv.records,q.chunks,z,w)
        return fingerprint(files),len(files),sum(map(len,files.values())),failed
    for row in Path(__file__).with_name('main.log').read_text().splitlines():
        if not row.startswith('proof '):continue
        pair,kind,packed,excluded,picks=json.loads(row[6:])
        if tuple(pair)!=p or not picks:continue
        x={i:bool(int(packed,16)>>i&1) for i in V}
        assert valid(x,B|T|set(G))
        if kind=='chunks':print('anchor',p,check(x))
        r,delta=picks[0]
        z=toggle(x,delta)
        assert valid(z,B|T-set(map(tuple,excluded))-{tuple(r)}) and not valid(z,[r])
        print('realized',p,kind,r,check(z))
        if kind=='chunks':print('predecessor',p,check(toggle(z,{2}),True))
    print('summary',p,dict(h))
if __name__=='__main__':
    by={p[:2]:(p,*rest) for p,*rest in problems()}
    with reader() as binary:
        for r,s,old,new in cases():
            if r==16:inspect(*by[r,s],old,new,binary)
