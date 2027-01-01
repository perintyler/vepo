"""Raw and reduced winners under unary chains and parentless extensions."""
from historybranches_structure_control import product,branches
from historyboth_entry_control import view


def run(where,build=False):
    count=0
    for a,b in product([None,*range(4)],[None,*range(5)]):
        extra=[(x,p) for x,p in [(4,a),(5,b)] if p is not None]
        graphs=[branches(2,bits)+extra for bits in product([False,True],repeat=2)]
        for n in range(4):
            for word in product(range(6),repeat=n):
                first=view(graphs[0],word)
                assert all(view(g,word)==first for g in graphs[1:])
                count+=1
    print(count,"joint unary observations")
