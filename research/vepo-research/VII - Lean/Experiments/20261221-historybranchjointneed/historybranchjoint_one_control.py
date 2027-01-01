"""Enumerate all multisets within the word budget and check isolated targets."""
from itertools import combinations_with_replacement
from historybranchjoint_pair_control import bits


def bags(n,d):
    for k in range(d+1):
        yield from combinations_with_replacement(range(n+4),k)


def run(where,build=False):
    count=0
    for n in range(4):
        found=set()
        for w in bags(n,2*n+1):
            row=[bits(n,s,w) for s in range(2**n)]
            for s,r in enumerate(row):
                if row.count(r)==1:
                    assert s in (0,2**n-1) or s.bit_count()==1
                    found.add(s)
            count+=1
        assert found=={0,2**n-1}|{1<<i for i in range(n)}
    print(count,"multisets with complete isolation spectrum")
