from wide263 import *
from source import fetch

def run263(donors,w):
    paths,D,B,u,uses=generate(donors,w)
    print('shape',len(paths),sum(len(set(row))for row in D),prod(len(set(row))for row in D),Counter(map(len,B)),w)
    if any(len(b)!=2 for b in B):return 'arity'
    S,A=make(D,B)
    print('instance',json.dumps([S,B,paths]))
    g=Graph(S,A,True,None,w)
    N=score(g,S,w)
    print('count',N,w)
    X=[tuple(row.index(row[j])for row in D)for j in range(len(donors))]
    old=Counter()
    for x,y in combinations(X,2):
        assert valid(x,u,uses)and valid(y,u,uses)
        so=route(x,y,A)
        old[size(so)]+=1
        for t in one(x,y,so):assert not violation(t,B)
    print('donors',old)
    parts=[]
    for Q in partition(S,A,w):
        if len(parts)>=128:return 'pieces'
        n=score(g,Q,w)
        if not n:continue
        F,steps=fold(Q,A,w)
        K=prod(m.bit_count()for m in F)
        boundsQ=bounds(envelope(Q,Q,A,w))
        upper=boundsQ[0][0]if boundsQ else 0
        print('region',n,[j for j,x in enumerate(X)if inside(x,Q)],K,upper,len(steps))
        parts.append((n,Q,K,upper))
    assert sum(p[0]for p in parts)==N
    if len(parts)!=2:return 'regions'
    (n,L,kl,l),(m,R,kr,r)=sorted(parts)
    k=sum(not x&y for x,y in zip(L,R))
    print('separation',k)
    if max(l,r)>k:return 'internal'
    found=False
    for pivot,cases,V,H in policies(L,R,A,w):
        print('policy',pivot,[bool(pol)for _,c,pol,U in cases])
        if cases and all(pol for _,c,pol,U in cases):
            found=True;break
    if not found:return 'policy'
    verify(L,R,A,V,H,cases,w)
    observed=set()
    hist=Counter()
    if pivot is not None:observed.add(pivot)
    for b,Q,keep,proj in regions(L,R,A,pivot if pivot is not None else 0,cases,w):
        P,T=proj
        scope=[i for i in range(len(L))if any(len(set(f[i].values()))>1 for f in proj)]
        observed.update(scope)
        U=list(signature(L,A,P,w));Z=list(signature(Q,A,T,w))
        print('class',b,len(keep),scope,len(U),len(Z))
        for (x,h),(y,t)in product(U,Z):
            w.charge('join',1,200000)
            w.charge('dot',len(keep)*len(L))
            d=min(sum(c[i][a,b]for i,(a,b)in enumerate(zip(x,y)))for c in keep)
            hist[d]+=h*t
    assert sum(hist.values())==m*n
    print('summary',sorted(observed),dict(sorted(hist.items())))
    return 'exact'

if __name__=='__main__':
    root=Path(__file__).parent.parent
    history=(root/'midpoint174'/'history.txt').read_text().splitlines()
    prior=ast.literal_eval((root/'donors243'/'shape.log').read_text().splitlines()[0])
    donors={}
    groups=[]
    for run,folder in zip(['transfer139','midpoint174'],sys.argv[1:],strict=True):
        ix=json.loads((root/run/'sources.json').read_bytes())
        groups.append(set())
        for ref in ix:
            assert ref not in donors and ref not in prior
            donors[ref]=fetch(ix,folder,ref)
            groups[-1].add(ref)
    assert list(map(len,groups))==[10,6]
    for label,group in zip('ABC',groups+[set(donors)]):
        refs=sorted(group,key=history.index,reverse=True)
        print(label,[history.index(r)for r in refs],refs,flush=True)
        w=Work()
        try:reason=run263([donors[r]for r in refs],w)
        except OverflowError as e:reason=str(e)
        print('end',label,reason,w,flush=True)
