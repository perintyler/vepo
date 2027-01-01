"""Use the Lean length function and its actual extension edges."""
from itertools import permutations
from historyreachfree_search_control import graphs,answer
from historyunknown_raw_control import emit
from historyclosed_controls import execute


def probes(where,n):
    pairs=list(permutations(range(n),2))
    src="#eval do\n"+"".join(f"  IO.println (HistoryPairRead.length {x} {y} 1)\n" for x,y in pairs)
    keys=[(x,y,int(k)) for (x,y),k in zip(pairs,execute(where,src),strict=True)]
    assert all(k==2+int(x<y) for x,y,k in keys)
    return dict(zip(pairs,emit(where,keys),strict=True))


def detect(g,qs):
    return [(x,y) for (x,y),ext in qs.items() if answer(g+ext,[x,100])[1]==y]


def run(where,build=False):
    qs=probes(where,4)
    count=0
    for g in graphs(4):
        assert sorted(detect(g,qs))==sorted(g)
        count+=len(qs)
    print(count,"edge probes")
