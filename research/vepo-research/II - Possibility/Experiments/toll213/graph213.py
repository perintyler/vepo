from trial174 import triples174
from fallback167 import *
from paired_costs import component
def vertices(recs,w):
    U=[]
    V=[]
    for i,(a,b,c,y,m) in enumerate(recs):
        if c and a&~b:U.append((i,1,a&~b,b,c,y,m))
        if c and b&~a:V.append((i,0,b&~a,a,c,y,m))
    opt=U+V
    edges={1<<i:0 for i in range(len(opt))}
    for j,(_,_,p,q,c,y,m) in enumerate(U):
        w.charge("probe",len(V))
        for k,(_,_,r,s,v,z,_) in enumerate(V,len(U)):
            if (m|y)&z and p&~s and r&~q:
                edges[1<<j]|=1<<k
                edges[1<<k]|=1<<j
    edges={b:m for b,m in edges.items()if m}
    return {b:opt[b.bit_length()-1] for b in edges},edges

def parts(E):
    rem=sum(E)
    while rem:
        m=component(E,rem)
        yield m
        rem^=m

def allcases(args):
    yield from triples(args[:2])
    yield from triples174(args[2:])
def build(files,w):
    old,new,target=files
    g=Groups.compile(old,new)
    units={g.paths[j.bit_length()-1]:1<<i for i,m in enumerate(g.units)for j in bits(m)}
    paths,choices,n,reject,verify,stats=derive(files,w)
    recs=[]
    for p,(a,b) in zip(paths,reject):
        y=units.get(p,0)
        assert y or a==b
        recs.append((a,b,len(choices[p][2]),y,g.pred.get(y,0)))
    return g,paths,n,recs,verify,stats

if __name__=='__main__':
    for t,ids,files in allcases(sys.argv[1:]):
        w=Work()
        g,paths,n,R,verify,stats=build(files,w)
        O,E=vertices(R,w)
        comps=list(parts(E))
        print(t,ids,n,len(R),len(O),sum(v.bit_count()for v in E.values())//2,[(m.bit_count(),len({s for b in bits(m)for s in O[b][2:4]if s}))for m in comps],stats,w,flush=True)
        print("graph",t,json.dumps([n,g.units,g.pred,paths,R],separators=(',',':')),flush=True)
