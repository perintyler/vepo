from front669 import *
from line_edits import read_snapshot
from rust_observations import reader
from source_laws import Grounded
from source_space import SourceSpace
from visit_route import REFS
from attached_inverse import observe,lift
from attached_ordinal import fingerprint
from sample666 import minimums
from repair_sources import changed

def run():
    p,j,V,B,T,D,x,r=next(args for args in samples() if args[:2]==((16,0),5))
    choice=minimums()[p]
    assert valid(x,B|choice)
    old,new=map(read_snapshot,REFS)
    with reader() as binary:
        problem=SourceSpace(old,new,binary)
        inventory=Grounded(problem,binary)
        assert V==problem.a.source|problem.a.gates.keys()
        s=inventory.discovery['extra']
        assert set(inventory.clauses[:-s])|set(problem.guards)==B and set(inventory.clauses[-s:])==T
        K=[t[:5] for t in problem.chunks]
        assert set(D)==inventory.older|inventory.newer
        assert all(tuple(D[i])==tuple(K[i][2:4]) for i in D)
        a=problem.a
        image=observe(a.atlas.paths,a.atlas.materialize(lift(a.atlas,{i:x[i] for i in a.source},a.archive)),Work())
        active=labels(x,D)
        w=Work()
        ans=solve3(V,flips(B,T,D,x),K,x,w)
        print('input',fingerprint(image),len(active),sum(not valid(x,[t]) for t in T),len(choice),dict(w))
        prior={tuple(cost):set(z) for pair,k,cost,n,flag,weights,z in [json.loads(l[6:]) for l in Path(__file__).with_name('front.log').read_text().splitlines() if l.startswith("point ")] if tuple(pair)==p and k==j}
        assert len(ans)==6 and ans.keys()==prior.keys()
        for c,node in sorted(ans.items()):
            assert node[1]==1
            z=select(node,0)&V
            assert z==prior[c]
            y=toggle(x,z)
            assert labels(y,D)==active and valid(y,B|T)
            after,audit=problem.audit(inventory,y)
            paths=changed(image,after)
            assert price(V,K,x,z)==c and len(paths)==c[0]
            print('checked',json.dumps([c,paths,audit],sort_keys=True))
if __name__=='__main__':run()
