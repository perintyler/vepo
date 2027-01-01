"""Neighbors suffice to enforce the criterion, with counterexamples outside it."""
from historybranchpool_flip_control import product,local,signature
from historybranchreduced_law_control import subsets
from historycorpusnumber_first_control import faithful
from historycapacity_systems_control import profile,transfers
from historycorpusrecode_demand_control import graph


def run(where,build=False):
    n=2
    count=missing=0
    for states,gs in product(product(range(3),repeat=4),subsets(range(4))):
        demands=[s for s,b in enumerate(states) if b==2]
        present=[s for s,b in enumerate(states) if b]
        t=[(x,False) for x in present]+[(x,True) for x in demands]
        rows=[signature(s,gs) for s in range(4)]
        codes=[rows.index(r) for r in rows]
        exact=faithful(t,range(4),codes)
        full=all(local(n,s,gs) for s in demands)
        assert not full or exact
        if full:
            def checks(f):
                p=[profile(graph([t],f,k)) for k in [2,3,4]]
                return [transfers(a,b) for a in p for b in p]
            assert checks(codes)==checks(range(4))
        if all((s^(1<<i)) in present for s in demands for i in range(n)):
            assert exact==full
            count+=1
        else:
            missing+=exact and not full
    assert missing
    print(count,"neighbor cases and",missing,"sparse acquisitions needing fewer distinctions")
