"""Compare binary tests with a larger weight box and demonstrate zero-byte dependence."""
from historycapacity_systems_control import product,accepted,transfers,cases,profile
from historyresidence_budget_control import fits


def run(where,build=False):
    ps=list(map(profile,cases()))
    ok={(i,j) for i,j in product(range(len(ps)),repeat=2)}
    for slots,size,w in product(range(3),range(7),product(range(4),repeat=2)):
        seen=accepted((slots,size,w))
        ok={(i,j) for i,j in ok if not seen[i] or seen[j]}
    assert ok=={(i,j) for i,j in product(range(len(ps)),repeat=2) if transfers(ps[i],ps[j])}
    for slots,size,w in product(range(3),range(1,4),product(range(2),repeat=2)):
        cap=(slots,size,w)
        assert fits(cap,[0])==fits(cap,[1])
    cap=(1,1,(0,2))
    assert fits(cap,[0]) and not fits(cap,[1])
    print(len(ok),"transfers, positive-byte binary counterexample")
