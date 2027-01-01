"""Compare isolated and unary assignments on a pair and its repeated form."""
from itertools import permutations
from historybridge_route_control import graphs
from historyboth_entry_control import view


def run(where,build=False):
    pair=[0,1]
    rep=[0,0,1]
    (hi,lo,*_),(x,y,s,c,d,l,t)=graphs(where,[(pair,0,1),(rep,0,1)])
    assert view(hi,pair)!=view(lo,pair)
    assert all(view(hi,[a,a,b])==view(lo,[a,a,b]) for a,b in permutations(pair))
    tips=list(range(t,t+3))
    for v in permutations(pair+tips,3):
        assert view(x,v)==view(y,v)
    assert view(x,rep)!=view(y,rep)
    edges=list(zip(tips,rep))
    assert view(x+edges,tips)!=view(y+edges,tips)
    print("repeated pair misses uniform deletion, 60 isolated triples miss split, unary tips detect")
