"""Check every single append against all reduced subsets for small families."""
from itertools import product,combinations
from historybranchreduced_extension_control import extend
from historybranches_structure_control import branches
from historyboth_entry_control import view


def subsets(xs):
    return [w for n in range(len(xs)+1) for w in combinations(xs,n)]


def run(where,build=False):
    count=0
    for n in range(1,5):
        graphs=[branches(n,bits) for bits in product([False,True],repeat=n)]
        keys={tuple(view(extend(n,g),[i,n+3])[2] for i in range(2,n+2)) for g in graphs}
        assert len(keys)==2**n
        words=subsets(range(n+3))
        for ps in subsets(range(n+2)):
            extra=[(n+2,x) for x in ps]
            signatures={tuple(view(g+extra,w)[2] for w in words) for g in graphs}
            assert len(signatures)<=2**(n-1)
            count+=1
    print(count,"single append menus losing at least one bit")
