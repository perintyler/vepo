from small688 import *
def restore(a,k,d,m):
    u=lambda i:literal(-i if abs(i) in m else i,2*k+1)
    for r in sorted(a.B):
        if scope(r)&m:yield ('row',r),tuple(map(u,r))
    for j,r in a.obs.items():
        if not scope(r)&m:
            assert j not in d
            continue
        for i in r:yield ('obs',j,r),(-key(j),u(i))
        yield ('obs',j,r),(key(j),*(-u(i) for i in r))
def probe(a,out,C,f,w):
    f=f|{TRUE}
    records={}
    for k,((c,d),[(mask,_)]) in enumerate(sorted(out.items())):
        m={i for i in a.x if flip(i,k) in f}
        assert m==mask and len(m)==c[2]
        for tag,r in restore(a,k,d,m):
            if f.intersection(r) or any(-i in r for i in r):continue
            q=tuple(sorted({i for i in r if -i not in f}))
            records[k,q]=tag
    print('obligations',len(records))
    ok=refuted(sorted(C),[tuple(-i for i in q) for k,q in records],w)
    bad=[(k,q,tag) for ((k,q),tag),v in zip(records.items(),ok) if not v]
    print('missing',len(bad),dict(w))
    for r in bad[:20]:print('open',r)
    return bad
if __name__=='__main__':
    a,S,out=active()
    C,f,free=infer(a,out,Work(),1,False)
    proved=set()
    w=Work()
    for step in range(3):
        bad=probe(a,out,C,f,w)
        ready=set(range(3))-{k for k,q,tag in bad}-proved
        print("ready",step,sorted(ready))
        if not ready:break
        proved.update(ready)
        if len(proved)==3:break
        for k in ready:
            C.update((-flip(i,k),) for i in a.x if flip(i,k) not in f)
        f,res=simplify_units(sorted(C),w)
        tests=[(key(j) if j not in a.input else -key(j),) for j in free]
        hits=refuted(sorted(C),tests,w)
        print('hits',hits,dict(w))
        C.update((-t,) for (t,),ok in zip(tests,hits) if ok)
        f,res=simplify_units(sorted(C),w)
    print('result',sorted(proved),dict(w))
