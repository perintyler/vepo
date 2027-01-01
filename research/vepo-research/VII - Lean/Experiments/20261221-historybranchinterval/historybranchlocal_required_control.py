"""Required mask counts and failure of neighbor tests alone."""
from historybranchlocal_chain_control import required,model,joint


def run(where,build=False):
    count=0
    for n in range(9):
        for s in range(2**n):
            k=s.bit_count()
            suite={t for t in range(2**n) if required(s,t)}
            assert len(suite)==n+2**n-2**k-2**(n-k)+1
            count+=1
    row=[joint(model(2,t),[2,3,5,5]) for t in range(4)]
    assert row[1]==row[2] and row[1] not in (row[0],row[3])
    print(count,"required sets and an incomparable alias")
