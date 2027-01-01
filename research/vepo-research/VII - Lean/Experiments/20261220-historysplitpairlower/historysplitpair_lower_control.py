"""One extra price forces a capacity drop at depth one and two."""
from historysplitpair_search_control import possible


def run(where,build=False):
    checks=0
    for k in [1,2,3]:
        for n in range(1,3**(k-1)+2):
            for box in [(1,n,1,n+1),(0,n,1,n+1),(0,n+1,1,n)]:
                can=possible(*box,k)
                assert not can or n<=3**(k-1)
                if box[1]==n:
                    assert can==(n<=3**(k-1))
                checks+=1
    print(checks,"games on unequal intervals",possible.cache_info())
