from leaf402 import collect,Path,REFS,defaultdict,Counter,json,re,sys,fetch
from spelling_cost import Work,bits,subsets
from random import Random
from functools import reduce
from operator import or_

def load(root,L):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    a,b=[fetch(ix,root,r) for r in REFS]
    paths=sorted(a.keys()|b.keys())
    assert not any(y.startswith(x+"/") for x in paths for y in paths)
    L.charge("checks",len(paths)**2)
    changed=[p for p in paths if a.get(p)!=b.get(p)]
    groups=[]
    for part in collect(root):
        row=defaultdict(set)
        for path,s in part:
            if re.fullmatch(rb"[a-zA-Z_]\w*",s.encode()):row[path].add(s)
        groups.append(row)
    assert all(groups[0][p]==groups[1][p] for p in paths if p not in changed)
    return changed,[(groups[0][p],groups[1][p]) for p in changed],set().union(*(groups[0][p] for p in paths if p not in changed))

def discover(data,fixed,L):
    positive=Counter()
    negative=Counter()
    for i,(a,b) in enumerate(data):
        L.charge("names",len(a)+len(b))
        for s in a:negative[s]|=1<<i
        for s in b:positive[s]|=1<<i
    fixed=fixed|{s for s in positive if positive[s]&negative[s]}
    clauses={s:(negative[s],positive[s]) for s in sorted((negative.keys()|positive.keys())-fixed)}
    return fixed,clauses

def assemble(data,fixed,x):
    return fixed.union(*(d[x>>i&1] for i,d in enumerate(data)))
def union(fixed,clauses,x):
    return fixed|{s for s,(a,b) in clauses.items() if a&~x or b&x}
def components(scopes):
    out=[]
    for m in scopes:
        if not m:continue
        keep=[]
        for v in out:
            if v&m:m|=v
            else:keep.append(v)
        out=keep+[m]
    return sorted(out,key=int.bit_count)
def stats(clauses):
    scopes={a|b for a,b in clauses.values()}
    active=reduce(or_,scopes,0)
    visible=reduce(or_,(m for m in scopes if m.bit_count()==1),0)
    hidden=active^visible
    boundary=reduce(or_,(m&visible for m in scopes if m&hidden),0)
    print("clauses",len(clauses),len(set(clauses.values())),len(scopes),"widths",sorted(Counter(m.bit_count() for m in scopes).items()))
    print("active",active.bit_count(),"visible",visible.bit_count(),"hidden",hidden.bit_count(),"boundary",boundary.bit_count())
    for d in (active,hidden,hidden|boundary):
        groups=components([m&d for m in scopes if m&d and (d==active or m&hidden)])
        print("groups",sorted(Counter(v.bit_count() for v in groups).items()),"rows",sum(1<<v.bit_count() for v in groups))
    return active,visible
def main():
    L=Work()
    paths,data,fixed=load(sys.argv[1],L)
    f,C=discover(data,fixed,L)
    a,b=[assemble(data,fixed,x) for x in (0,-1)]
    moved={s for s,(i,j) in C.items() if i and j}
    assert (len(a),len(b),len(a^b))==(1161,1763,642)
    assert moved==(a&b)-f
    print("changed",len(paths),"always",len(f),"intermittent",len(moved),"old",len(a-b),"new",len(b-a))
    active,visible=stats(C)
    print("unstable",sorted(Counter((i.bit_count(),j.bit_count()) for s,(i,j) in C.items() if i and j).items()))
    rng=Random(471)
    for x in [0,-1]+[rng.getrandbits(len(data)) for _ in range(128)]+sorted({C[s][0] for s in moved}):
        L.charge("check",len(C)+sum(len(d[x>>i&1]) for i,d in enumerate(data)))
        assert union(f,C,x)==assemble(data,fixed,x)
    if moved:
        s=min(moved)
        i,j=C[s]
        assert s not in assemble(data,fixed,i)
        print("witness",s,[paths[k.bit_length()-1] for k in bits(i)],[paths[k.bit_length()-1] for k in bits(j)])
    print(dict(L))
if __name__=="__main__":main()
