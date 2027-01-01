from common683 import *
from independent672 import verify
from counter672 import Meter
def test(p,j,a):
    w=Work()
    n,choose,G,facts,gap=analyze(a,w)
    assert not gap
    V=set(a.x)
    B=a.B|signed(a.obs,a.input)
    k,pick=book(V,G,w)
    assert k and verify(V,G,{},Meter())[0]==k and verify(V,B,{},Meter())[0]==n
    r,_=simplify_units(sorted(B),w)
    s,_=simplify_units(sorted(G),w)
    diff=s-r
    H=B|{(t,) for t in diff}
    q,_=book(V,H,w)
    required=sorted(diff,key=abs)
    if len(required)>128:raise OverflowError('essential')
    keep=set(diff)
    for i in required:
        if simplify_units(sorted(B|{(t,) for t in keep-{i}}|{(-i,)}),w) is None:keep.remove(i)
    Y=B|{(t,) for t in keep}
    assert book(V,Y,w)[0]==q
    print('verify',p,j,len(diff),len(keep),k==q,sorted(keep,key=abs),str(Fraction(k,n)),dict(w))
    if k!=q:return
    for i in keep:
        assert book(V,(Y-{(i,)})|{(-i,)},w)[0]>0
    print("necessary",p,j,len(keep))
if __name__=='__main__':
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for p,j,V,B,T,D,x,r in samples():test(p,j,Pair(x,B,B|T,D,groups[p]))
