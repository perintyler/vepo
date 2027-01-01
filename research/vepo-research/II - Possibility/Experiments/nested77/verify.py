from model import *
import random,itertools
rng=random.Random(7701)
data=load(Path(sys.argv[1]))
names,ds,obs,defs=data
vs=[p for p,m in enumerate(ds) if m>1]
group=defaultdict(set)
for (p,name,body,target,kind),active in obs.items():group[p,name,body].add(active)
print('inconsistent',sum(len(v)>1 for v in group.values()))
assert all(len(v)==1 for v in group.values())
D=Counter()
def check(masks,boxes):
    return not any(all(masks[i]&m for i,m in b) for b in boxes)
def direct(data,choice,mode):
    names,ds,obs,defs=data
    groups=defaultdict(set)
    for (p,name,body,t,k),active in obs.items():
        if not active&choice[p]:continue
        providers=defs.get(t,{})
        unique=len(providers)==1 and all(len(v)<=1 for v in next(iter(providers.values())))
        if not unique and (mode=='U' or mode=='D' and k!=2):continue
        for q,items in providers.items():
            D['charges']+=1
            assert D['charges']<30000000
            if p==q:continue
            key=(p,name,body)
            if mode!='B':key+=(t,)
            if mode not in ('B','J'):key+=(q,)
            if not active&1:groups[key].add(p)
            if items[choice[q].bit_length()-1]!=items[0]:groups[key].add(q)
    return all(len(s)<=1 for s in groups.values())
for mode in 'UDMJB':
    dom,boxes,(n,k,selected)=json.loads(Path(mode+'.json').read_text())
    positives=0
    for _ in range(12):
        z=[1]*len(ds)
        for i,x in zip(vs,selected if _<4 else dom):z[i]=rng.choice(list(bits(x)))
        p=[z[i] for i in vs]
        valid=direct(data,z,mode)
        assert valid==check(p,boxes)
        positives+=int(valid)
        if _<4:assert valid
    print('random',mode,positives)
# An actual ternary is indispensable iff its forbidden choices can survive
# all binary restrictions and have pair projections in legal full compositions.
def extend(seed,boxes):
    @lru_cache(None)
    def visit(d):
        D['nodes']+=1
        assert D['nodes']<100000
        if not all(d):return None
        for b in boxes:
            if all(d[i]&s for i,s in b):
                for i,s in b:
                    if d[i]&~s:
                        v=list(d)
                        v[i]&=~s
                        out=visit(tuple(v))
                        if out:return out
                return None
        return tuple(x&-x for x in d)
    return visit(tuple(seed))
def isolate():
    binary=[b for b in boxes if len(b)==2]
    for b in boxes:
        if len(b)!=3:continue
        target=list(dom)
        for i,s in b:target[i]&=s
        y=extend(target,binary)
        if not y:continue
        for i,j in combinations(range(len(dom)),2):
            d=list(dom)
            d[i],d[j]=y[i],y[j]
            if not extend(d,boxes):break
        else:
            assert not check(y,boxes)
            print('irreducible',b,y)
            return
    print('no witness in one representative per ternary')
isolate()
for _ in range(100):
    n=rng.randrange(2,5)
    ds=tuple(3 for i in range(n))
    obs={}
    defs=defaultdict(dict)
    for p in range(n):
        for j in range(2):
            for t in range(3):
                if rng.randrange(2):obs[p,p,j,t,0]=1<<j
                if rng.randrange(2):defs[t].setdefault(p,[[],[]])[j].append(rng.randrange(2))
    data=list(range(n)),ds,obs,defs
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):boxes=constraints(data,'B')
    stats=Counter()
    ans,size,sel=solve(ds,boxes,stats)
    total=best=0
    for x in itertools.product(range(1,4),repeat=n):
        D['tiny']+=1
        if all(y in [1,2] for y in x):assert check(x,boxes)==direct(data,x,'B')
        if check(x,boxes):
            vol=math.prod(v.bit_count() for v in x)
            best=max(best,vol)
            total+=vol==1
    assert (ans,size)==(total,best)
print(D)
