"""Compare every small menu with the threshold and binary witness."""
from historycorpusgroups_columns_control import menus


def binary(sites,m):
    return [{i for j,i in enumerate(sites,1) if (j>>q)&1} for q in range(m)]


def full(sites,groups):
    return len({tuple(i in g for g in groups) for i in [None,*sites]})==len(sites)+1


def run(where,build=False):
    count=0
    for n in range(6):
        sites=range(1,n+1)
        for m in range(4):
            expected=n+1<=2**m
            assert full(sites,binary(sites,m))==expected
            assert any(full(sites,g) for g in menus(sites,m))==expected
            count+=1
    print(count,"full recovery thresholds")
