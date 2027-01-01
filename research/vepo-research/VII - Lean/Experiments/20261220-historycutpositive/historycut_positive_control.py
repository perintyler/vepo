"""Ordinary and direct tests respond differently to the same source."""
from historydag_cut_control import emit
from historybridge_route_control import graphs
from historyboth_entry_control import view


def run(where,build=False):
    w=[0,1]
    (hi,lo,*_),=emit(where,[(w,1)])
    (x,y,*_),=graphs(where,[(w,0,1)])
    rep=[0,0,1]
    a,b=view(hi,rep),view(lo,rep)
    assert a[0]==b[0]==w and a[1]==b[1] and a[2]!=b[2]
    assert view(x,rep)==view(y,rep) and view(x,w)!=view(y,w)
    split=[0,0,1]
    (h,g,*_),=emit(where,[(split,0)])
    assert view(h,w)==view(g,w)
    ext=[(100,0),(101,0),(102,1)]
    tips=[100,101,102]
    assert max(max(e) for e in h)<100
    assert view(h+ext,tips)!=view(g+ext,tips)
    print("ordinary dedup diagnoses pair, exposed route hides it, unary triple diagnoses split")
