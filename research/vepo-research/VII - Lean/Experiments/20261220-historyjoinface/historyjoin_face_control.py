"""Check first-occurrence order and distinguish a merged input from a repeated tip."""
from historyjoin_path_control import emit,edges
from historyshape_probe_control import faces
from forkexit_family_control import observe
from range_order_control import answer


def run(where,build=False):
    w=[3,2,1,3,0,1]
    cases=[(w,v,[0,1,0,1],[0,1,1,0],12,1) for v in faces(w)]
    for case,(a,b,q,r) in zip(cases,emit(where,cases),strict=True):
        v=case[1]
        graph=edges(a+b)+[(0,2),(1,2)]
        assert observe(graph,q)[0]==list(dict.fromkeys(r))
        assert [dict(zip(w,q))[i] for i in v]==r
    a,b,q,r=next(emit(where,[([0,0],[0,0],[0],[1],12,1)]))
    assert answer(edges(a+b),r)==(0,r[0]) and answer(edges(a),[15,15])==(0,15)
    assert r[0]!=15
    print(len(cases),"mixed faces, single repeated tip changes winner across stages")
