"""Answer factorization over observed fibers and unseen keys."""
from itertools import product


def run(where,build=False):
    masks=list(product(range(2),repeat=3))
    count=0
    for flags,f,obs in product(masks,repeat=3):
        xs=[x for x in range(3) if flags[x]]
        valid=False
        for dec in product(range(2),repeat=2):
            t=xs+[None]+xs[::-1]
            out=[None if x is None else dec[f[x]] for x in t]
            want=[None if x is None else obs[x] for x in t]
            assert (out==want)==all(dec[f[x]]==obs[x] for x in xs)
            valid|=out==want
        assert valid==all(f[x]!=f[y] or obs[x]==obs[y] for x,y in product(xs,repeat=2))
        count+=1
    # Empty support does not manufacture a total function Unit -> Empty.
    assert not list(product([],repeat=1))
    print(count,"observer, support and coding cases")
