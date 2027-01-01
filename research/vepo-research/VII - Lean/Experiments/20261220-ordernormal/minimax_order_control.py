"""Compare singleton-first, unrestricted and cuts-first worst-case costs."""
from functools import cache
from itertools import product


@cache
def best(sizes,mixed=False):
    if len(sizes)<2:
        return max(0,sum(sizes)-1)
    values=[max(best(sizes[:i],mixed),best(sizes[i:],mixed))
            for i in range(1,len(sizes))]
    if mixed:
        for i,n in enumerate(sizes):
            smaller=sizes[:i]+((n-1,) if n>1 else ())+sizes[i+1:]
            values.append(best(smaller,True))
    return 1+min(values)


def run(where,build=False):
    checked=0
    for m in range(6):
        for sizes in product(range(1,4),repeat=m):
            assert best(sizes)==best(sizes,True)
            checked+=1
    # Asking for an individual before a central cut can increase worst-case depth.
    assert best((1,1,1,1))==2 and 1+best((1,1,1))==3
    # Moving a singleton below a cut may lengthen its yes-path from one to two.
    assert best((2,1))==2 and 1+best((1,1))==2
    print(checked,"layouts, no advantage from unrestricted singleton timing")
