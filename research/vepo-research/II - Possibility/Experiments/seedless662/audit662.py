from batch662 import *
def readresults():
    results={}
    path=Path(__file__).parent
    for name in ['fresh','batch']:
        for l in (path/(name+'.log')).read_text().splitlines():
            if l.startswith('result '):
                p,C=json.loads(l[7:])
                results[tuple(p)]={frozenset(map(tuple,e)) for e in C}
    assert len(results)==9
    return results
def verify(p,V,B,T,D,C):
    print('start',p,len(C))
    w=Work()
    full=Projection(V,sorted(B|T),D)
    weak=Projection(V,sorted(B),D)
    target,H=subsets(full,weak,D,w)
    ids=defaultdict(list)
    for j in H:ids[target.group[j]].append(j)
    queries=defaultdict(list)
    for M,R in pack(target,H,16):
        g,E=joint(V,B,R,sorted(T),Work())
        index={t:1<<i for i,t in enumerate(sorted(set(g.values())))}
        masks=[(sum(index[t] for t in e),s) for e,s in E]
        cached={}
        for edge in M.edges:
            for q in product(*(ids[t] for t in edge)):
                w.charge('instances',1,200000)
                y=sum({index[g[j]] for j in q})
                if y not in cached:
                    w.charge('match',len(masks))
                    cached[y]=frozenset(minimize({s for m,s in masks if m&y==m},w))
                family=cached[y]
                assert family and frozenset() not in family
                queries[family].append(q)
    factors=[]
    for u,rows in components(C):
        Y=set(u)
        w.charge('local',1<<len(u),200000)
        sets=[{r for i,r in enumerate(u) if b>>i&1} for b in range(1<<len(u))]
        leaves=[z for z in sets if all(e&z for e in rows) and all(any(e&z=={r} for e in rows) for r in z)]
        assert leaves
        factors.append((Y,leaves))
    points=defaultdict(list)
    verified=[]
    for family,qs in queries.items():
        for term in sorted(family,key=sorted):
            for q in qs:
                points[term].append(tuple(t for i in q for t in D[i] if t!=TRUE))
        scope=set().union(*family)
        options=[leaves for Y,leaves in factors if Y&scope]
        w.charge('cover',prod(map(len,options)),200000)
        for elements in product(*options):
            z=set().union(*elements)
            assert any(term<=z for term in family)
        verified.append((family,qs[0]))
    for term,qs in points.items():
        for q,ok in zip(qs,refuted(sorted(B|term),qs,w),strict=True):
            if ok:continue
            flags=refuted(sorted(B|term),[q+(t,) for i in sorted(V) for t in [i,-i]],w)
            choices=[i for i,a,b in zip(sorted(V),flags[::2],flags[1::2],strict=True) if a and b]
            assert choices
            print('branch',p,q,sorted(term),choices)
    print('proved',p,len(queries),len(points),sum(map(len,points.values())),dict(w))
    stats=Counter()
    for c in sorted(C,key=sorted):
        options=[q for family,q in verified if all(term&c for term in family)]
        assert options
        q=min(options,key=lambda q:(len(q),q))
        pins={t for j in q for t in D[j]}-{TRUE}
        rows=sorted(B|(T-c))
        work=Work()
        x=model(V,rows,tuple(sorted(-t for t in pins)),[],work)
        assert x and valid(x,rows) and set(q)<=labels(x,D)
        assert {r for r in T if not valid(x,[r])}==c
        assert refuted(sorted(B|T),[tuple(sorted(pins))],w)[0]
        assert max(work.values())<=40000000
        stats.update(work)
        print("witness",json.dumps([p,q,sorted(c),hex(sum(1<<i for i in V if x[i]))]))
    print("verified",p,len(C),dict(stats))
    n,rank,unrank,hist,irr,free,thin,sizes=book(C,T,w)
    for i in [0,n//3,n-1]:
        z=unrank(i)
        assert rank(z)==i and all(e&z for e in C)
    print("family",p,len(T),len(T)-free,free,sum(hist.values()),sum(irr.values()),min(hist),hist[min(hist)],sizes)
    if p[0]==16:
        old=Path(__file__).parent.parent/'alllaws661/part.log'
        _,A,U,K=next(json.loads(l[6:]) for l in old.read_text().splitlines() if l.startswith('cover ') and tuple(json.loads(l[6:])[0][:2])==p)
        assert C=={frozenset(map(tuple,e)) for e in K}|{frozenset([tuple(r)]) for r in A}
if __name__=='__main__':
    data0=readresults()
    for args in trials():verify(*args,data0[args[0]])
