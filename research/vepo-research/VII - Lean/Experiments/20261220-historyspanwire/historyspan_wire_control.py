"""Check both extension sizes and mixed faces, including old aliases."""
from historyjoin_path_control import emit,edges
from historyshape_probe_control import faces
from forkexit_family_control import observe
from historyspan_controls import execute


def cases():
    for w in [[0,1],[0,0,1],[2,1,0,2,1],[0]*41+[1]]:
        for v in faces(w):
            for k in range(3):
                for f in [[0,0,0],[0,1,0]]:
                    yield w,v,f,[1,2,3],100,k


def run(where,build=False):
    cs=list(cases())
    code="#eval do\n"+"".join(f"  IO.println (size {k} {len(set(w))})\n" for w,_,_,_,_,k in cs)
    ns=list(map(int,execute(where,code)))
    equal=0
    for (w,v,f,d,b,k),(a,t,q,r),n in zip(cs,emit(where,cs),ns,strict=True):
        assert len(a)==2*k+1+len(set(v))
        assert len(a)+len(t)<=n==2*k+1+2*len(set(w))
        assert observe(edges(a+t),q)[0]==list(dict.fromkeys(r))
        equal+=int(n==len(a)+len(t))
    assert 0<equal<len(cs)
    print(len(cs),"wire sizes,",equal,"use the full bound for this construction")
