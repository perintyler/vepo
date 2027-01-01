"""Raw binary tests with explicit multiplicities and cost checks."""
from itertools import product
from historyprobe_input_control import programs,edges,view
from historycut_reach_control import chains
from range_order_control import answer


def run(where,build=False):
    _,(hi,lo)=chains(where)
    words=[list(w) for k in range(2,6) for w in product([0,1],repeat=k) if len(set(w))==2]
    words.extend([[2,3,2,4],[5,8,9,8,7,5],[17,4,4,4,3]])
    for w,(rs,q) in zip(words,programs(where,"binary",words),strict=True):
        extra=edges([0,1],hi,rs,q,2)
        a=w.count(w[0])
        total=len(w)+3*a
        assert answer(hi+extra,q)==(total,1)
        assert answer(lo+extra,q)==(total,5+sum(w))
        assert view(hi+extra,q)[0]==view(lo+extra,q)[0]==list(dict.fromkeys(q))
    print(len(words),"binary comparisons with predicted tie and exact cost")
