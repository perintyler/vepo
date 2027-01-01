"""Pool every subset and evaluate the one-deletion alternatives."""
from historybasis_list_control import implies,indices,N


def run(where,build=False):
    B=(1<<5)|(1<<6)
    assert implies(B,(1<<N)-1)
    assert all(not implies(B^(1<<k),(1<<N)-1) for k in indices(B))
    seen=set()
    for x in range(1<<N):
        hits=[k for k in indices(B) if bool(x&B)!=bool(x&(B^(1<<k)))]
        assert len(hits)<=1
        seen.add(tuple(hits))
    assert seen=={(),(5,),(6,)}
    assert [bool(x&B) for x in [B,B^(1<<5),B^(1<<6)]]==[True]*3
    print(1<<N,"possible pools, effects",sorted(seen))
