from events import *
import random
from match import match,graph
def requirements(data):
    names,ds,obs,defs=data
    callers=defaultdict(set)
    stats=Counter()
    for (p,n,h,t,k),active in obs.items():
        callers[p,n,h,active].add(t)
    var=[i for i,x in enumerate(ds) if x>1]
    for (p,n,h,active),targets in callers.items():
        parts=[]
        for q in var:
            if q==p:continue
            rel=[defs[t][q] for t in sorted(targets) if q in defs.get(t,{})]
            rows=[tuple(tuple(v[i]) for v in rel) for i in range(ds[q].bit_count())]
            stats['lookup']+=len(rel)*len(rows)
            if len(set(rows))>1:
                parts.append((q,rows))
        yield p,active,parts
    print(stats)
def verify(src):
    data=load(src)
    names,ds,obs,defs=data
    var=[i for i,x in enumerate(ds) if x>1]
    suite=json.loads(Path('suite.json').read_bytes())
    assert len(suite)==2016==len(set(map(tuple,suite)))
    for j,k in enumerate(var):assert {s[j] for s in suite}==set(range(ds[k].bit_count()))
    maps=[dict(zip(var,r,strict=True)) for r in suite]
    work=Counter()
    for p,active,parts in requirements(data):
        v=math.prod(len(set(z)) for q,z in parts)
        work['events']+=v
        work['max']=max(work['max'],v)
        if not parts and active==ds[p]:continue
        work['scalar']+=len(suite)*(1+len(parts))
        assert work['scalar']<=20000000
        got={tuple(z[m[q]] for q,z in parts) for m in maps if active>>m.get(p,0)&1}
        assert len(got)==v
    print('direct',work)
    # Mixed radix over sorted global masks as in dispatch75.
    files=defaultdict(list)
    for d,p,x,h in json.loads((base/'contexts76/keys.json').read_bytes()):files[p].append(x)
    digits=[[sorted(files[names[i]]).index(x) for x in files[names[i]]] for i in var]
    addresses=[]
    for z in suite:
        v=0
        for row,i in reversed(list(zip(digits,z,strict=True))):v=len(row)*v+row[i]
        addresses.append(v)
    assert len(set(addresses))==len(suite) and max(addresses)<2028876595200
    Path(sys.argv[2]).write_text(json.dumps(addresses)+'\n')
def tiny():
    rng=random.Random(7801)
    w=Counter()
    for _ in range(100):
        ds=(3,7)
        clique=[(1,7),(2,7)]
        rest=[(rng.randint(1,3),rng.randint(1,7)) for i in range(rng.randrange(6))]
        g=graph(ds,clique,rest,w)
        got=match(g,w,True)
        assert len(got)==len(set(got.values())) and all(g[v]>>j&1 for j,v in got.items())
        best=max(sum(i>=0 for i in cand) for cand in itertools.product(range(-1,len(g)),repeat=2)
                 if (cand[0]!=cand[1] or cand[0]==-1) and all(i<0 or g[i]>>j&1 for j,i in enumerate(cand)))
        assert len(got)==best
        rows=list(itertools.product(bits(3),bits(7)))
        def covers(batch):
            w['brute']+=1
            return all(any(a&i and b&j for i,j in batch) for a,b in clique+rest)
        opt=next(k for k in range(7) if any(covers(b) for b in itertools.combinations(rows,k)))
        if best==len(g):assert opt==2
        elif opt==2:w['inconclusive']+=1
    print('tiny',w)
if __name__=='__main__':
    verify(Path(sys.argv[1]))
    tiny()
