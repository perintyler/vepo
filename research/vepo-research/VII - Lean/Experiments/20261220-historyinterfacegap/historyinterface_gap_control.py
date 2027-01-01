"""Both raw-only shortcuts fail on the generated two-entry pair."""
from historyinterface_map_control import cases
from historyatomic_probe_control import separates
from historydag_cut_control import emit,distances,answer


def run(where,build=False):
    for (hi,lo,*_) in emit(where,[([0,0,1],j) for j in range(2)]):
        for graph in [hi,lo]:
            assert all(set(distances(graph,i))&{0,1}=={i} for i in [0,1])
        assert answer(hi,[0,0,1])!=answer(lo,[0,0,1])
        for p,q in cases:
            assert all(separates(hi,lo,[0,1],w) for w in p)
            assert not any(separates(hi,lo,[0,1],w) for w in q)
    print("two owners and two raw-only counterexamples")
