"""Verify symmetry and prefix length against both individual searches."""
from historypaired_decision_control import runs


def run(where,build=False):
    records={(c,i,j):qs for c,i,j,a,qs in runs(where)}
    saved=0
    for (c,i,j),qs in records.items():
        assert records[c,j,i]==qs
        for k in [i,j]:
            single=records[c,k,k]
            assert qs==single[:len(qs)]
            saved+=int(len(qs)<len(single))
    assert saved
    print(saved,"strict prefix comparisons over both sides")
