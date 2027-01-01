"""Independent search over aligned intervals under a budget."""
from functools import cache
from itertools import product
from minimax_weight_control import put


@cache
def place(remaining,start,end):
    if not remaining:
        return True
    w=1<<(remaining[0]-1)
    return any(place(remaining[1:],x+w,end) for x in range(0,end-w+1,w) if x>=start)


def run(where,build=False):
    checked=0
    for k in range(5):
        end=2**k
        for m in range(5):
            for xs in product(range(5),repeat=m):
                ys=tuple(i for i in xs if i)
                assert place(ys,0,end)==(put(xs)<=end)
                checked+=1
    assert not place((1,2,1),0,4) and place((2,1,1),0,4)
    assert place((1,1),0,2) and not place((1,1),1,2)
    assert place((5,),0,16) and not place((6,),0,16)
    print(checked,"placement budgets",place.cache_info())
