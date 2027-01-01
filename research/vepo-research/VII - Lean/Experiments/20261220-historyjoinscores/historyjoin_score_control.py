"""Threshold moves by total occurrence cost even across a second extension."""
from historyjoin_path_control import emit,edges
from historyboth_entry_control import short,double
from forkexit_family_control import observe
from range_order_control import answer


def run(where,build=False):
    cases=[(w,v,[0,1],[s,t],12,4)
           for w,v in [([2,0,1],[0,1]),([0,0,1],[0,0,1])]
           for s in range(4) for t in range(4)]
    tied=0
    for (w,v,f,d,B,k),(a,b,q,r) in zip(cases,emit(where,cases),strict=True):
        for g in [short,double]:
            result=observe(g+edges(a+b),q)
            s,i=answer(g,v)
            t=sum(d[x] for x in v)
            tied+=int(s==t)
            assert result[1 if w==v else 2]==(min(s,t)+2*len(v)+len(set(w)-set(v)),i if s<=t else B)
    assert tied
    print(2*len(cases),"comparisons,",tied,"old wins on ties")
