from helper547 import *
from preference_cores import simplify_units
from repair540 import search
from ordinal_diagram import compile_index,min_fill

def rules():
    p=Path(__file__).with_name('main.log')
    assert sha256(p.read_bytes()).hexdigest()=='7afc0a65d4998f9e44af413e6e6f47961a58790e3d41a19aaea1d8e8a0aa0222'
    return [(tuple(r[-1]),r[:7]) for r in json.loads(p.read_text().splitlines()[-1][5:])]

def main():
    a,F,C,T,W,base=instance()
    image,x,I,fixed,lost=solve(a,C,T,W)
    w=Work()
    data=rules()
    good=[c for i,t in enumerate(T) if i not in lost for c in t]
    rows=[c for c,r in data]
    pins,R=simplify_units(C+rows+good,w)
    free=x.keys()-set(map(abs,pins))
    graph={i:set() for i in free}
    for c in R:
        S=set(map(abs,c))
        for i in S:graph[i].update(S-{i})
    o,_=min_fill(graph,w)
    J=compile_index(free,R,o,w)
    print('passed',I[0],J[0],J[0]/I[0],len(free),len(R),dict(w))
    Q=[]
    for c,r in data:
        if simplify_units(C+[(-i,) for i in c],w) is not None:
            Q.append((c,r))
    print('possible',len(Q),dict(w))
    for c,r in Q[:3]:
        u=Work()
        v,n,z=search(1,x,C+[(-i,) for i in c],u)
        print('near',c,r,v,n,u['visit'],u['scan'])
        if not z:continue
        y=lift(a.atlas,{i:z[i] for i in a.source},a.archive)
        obs=observe(a.atlas.paths,a.atlas.materialize(y),Work())
        assert r[0] in obs
        names,=parse([obs[r[0]]],w)
        print('direct',fingerprint(obs),[t for t in names if t[:2]==tuple(r[1:3])])
if __name__=='__main__':main()
