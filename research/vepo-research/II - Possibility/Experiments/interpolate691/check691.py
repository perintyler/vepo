from interpolate691 import *
def convert(lists):
    cnf=set()
    for prefix,default in lists.values():
        r=[]
        for i,accept in prefix:
            if not accept:cnf.add(clean([*r,i]))
            r.append(-i)
        if not default:cnf.add(clean(r))
    return cnf
def lossless(B,V,targets,w):
    tests=[tuple(-t for t in r) for r in sorted(targets)]
    hits=refuted(sorted(B|V),tests,w)
    return [q for q,h in zip(tests,hits) if not h]
def compact(B,O,V,w):
    keep=[]
    src=sorted(B|O)
    rows=sorted(V,key=lambda q:(len(q),q),reverse=True)
    for j in range(0,len(rows),64):
        batch=rows[j:j+64]
        hits=refuted(src+keep+rows[j+64:],[tuple(-i for i in r) for r in batch],w)
        keep.extend(r for r,h in zip(batch,hits) if not h)
    return set(keep)
def check(a,H,keep,lists):
    w=Work()
    V=convert(lists)
    O=observation(a)
    assert all(6000<=abs(t)<6000+len(a.obs) for q in V for t in q)
    assert not lossless(H,O,V,w)
    for i in range(2):
        bad=lossless(a.B|O,V,keep,w)
        print('proof',i,len(V),sum(map(len,V)),len({abs(t) for r in V for t in r}),sorted(Counter(map(len,V)).items()),len(bad),bad[:5],dict(w))
        if not i:V=compact(a.B,O,V,w)
    return V
if __name__=='__main__':
    a,H,out=region()
    least,keep=trim(a,H,Work())
    lists=compile_all(a,H,keep)
    V=check(a,H,keep,lists)
