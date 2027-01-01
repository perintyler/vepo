from transfer263 import *
def compare(data,refs,ids,info):
    paths,D,B,u,uses=info
    old=sorted(ids,key=refs.index)
    wp=Work()
    p,v,b,h,t=generate([data[r]for r in old],wp)
    assert paths==p
    ss,aa=make(v,b)
    before=Graph(ss,aa,True,None,wp)
    n=score(before,ss,wp)
    oldG=list(partition(ss,aa,wp))
    K={i for i in range(len(ss))if not oldG[0][i]&oldG[1][i]}
    S,A=make(D,B)
    Q=tuple(sum(1<<row.index(buf)for buf in set(ver))for row,ver in zip(D,v))
    w=Work()
    g=Graph(Q,A,True,None,w)
    m=score(g,Q,w)
    assert m>=n
    print('old-new',n,m,'old-forced',sorted(K))
    X=[tuple(row.index(row[refs.index(r)])for row in D)for r in old]
    groups=sorted(partition(Q,A,w),key=lambda G:not inside(X[0],G))
    assert len(groups)==2
    L,R=groups
    assert inside(X[-1],R)
    for G in groups:
        Z,steps=fold(G,A,w)
        print('part',score(g,G,w),prod(x.bit_count()for x in Z),bounds(envelope(G,G,A,w))[0][:2])
    forced={i for i,(x,y)in enumerate(zip(L,R))if not x&y}
    d,mult,get=distance(L,R,A,w)
    print('forced',sorted(forced),'min-distance',d,mult)
    x,y=get(0)
    trip=walk(X[0],x,L,A,w)+walk(y,X[-1],R,A,w)
    assert all(valid(z,u,uses) and inside(z,Q)for z in trip)
    assert max(hamming(a,b)for a,b in zip(trip,trip[1:]))==d
    print('route',len(trip)-1,trip[0],trip[-1])
    hit=Counter()
    for z in trip:
        o=tuple(row.index(D[i][z[i]])for i,row in enumerate(v))
        if valid(o,h,t):continue
        sig={}
        for name,decl in h.items():
            for (i,line),mask in decl.items():
                if mask>>o[i]&1:
                    if name in sig:hit['duplicate',name,i]+=1
                    sig[name]=mask
        for k,mask in t.items():
            name,i,line=k
            if name in h and mask>>o[i]&1 and not mask&~union(h[name].values())and not mask&sig.get(name,0):
                why='ambiguous'if name not in u else 'exempt'if uses[k]&~union(u[name].values())else 'signature'
                hit[why,name,i]+=1
    print('drift',len(hit),hit.most_common(20))
    print('work',w)
if __name__=='__main__':
    root=Path(__file__).parent.parent
    history=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={}
    groups=[]
    for run,folder in zip(['transfer139','midpoint174'],sys.argv[1:],strict=True):
        ix=json.loads((root/run/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    refs=sorted(data,key=history.index,reverse=True)
    info=generate([data[r]for r in refs],Work())
    for ids in groups:compare(data,refs,ids,info)
