from prepare668 import *
from source668 import instances
from attached_inverse import observe,lift
from attached_ordinal import fingerprint

def read():
    return [(tuple(p),j,k,m,y,n,set(z)) for p,j,k,m,y,n,z in [json.loads(l[7:]) for l in Path(__file__).with_name("prepare.log").read_text().splitlines() if l.startswith('winner ')]]
def audit():
    docs={(p,j):(V,B,T,D,x) for p,j,V,B,T,D,x,r in samples()}
    selected=read()
    checked=0
    for p,a,K,w in instances():
        for key,j,k,m,score,n,z in selected:
            if key!=p:continue
            V,B,T,D,x=docs[p,j]
            y=toggle(x,z)
            assert valid(y,B|T) and labels(x,D)==labels(y,D)
            q=Work()
            def materialize(state):
                mapping=lift(a.atlas,{i:state[i] for i in a.source},a.archive)
                return observe(a.atlas.paths,a.atlas.materialize(mapping),q)
            before=materialize(x)
            after=materialize(y)
            delta={path for path in before.keys()|after.keys() if before.get(path)!=after.get(path)}
            changes=[(path,n0) for path,t,r,g,n0 in K if (holds(x,r) and holds(x,g))!=(holds(y,r) and holds(y,g))]
            assert delta=={path for path,n0 in changes}
            assert [len(delta),sum(n0 for path,n0 in changes),len(z)]==score
            print('image',p,j,k,score,fingerprint(before),fingerprint(after),dict(q))
            checked+=1
    assert checked==len(selected)==48
if __name__=='__main__':audit()
