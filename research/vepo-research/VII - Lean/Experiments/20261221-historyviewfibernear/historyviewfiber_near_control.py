"""Test a two-point refinement at every member of a nonsingleton class."""
from historyviewfiber_two_control import classes,pairs,coordinates


def refine(keys):
    ps=pairs(keys)
    cells=classes(keys)
    for cell in cells:
        if len(cell)>1:
            for x in cell:
                assert any(x in p and set(p)<=set(cell) for p in ps)
    return len(cells)


def run(where,build=False):
    base=coordinates(3)
    count=sum(refine(base+[tuple(m>>i&1 for i in range(8))]) for m in range(256))
    assert (0,3) in pairs(base+[tuple((x&1)^(x>>1&1) for x in range(8))])
    print(count,"classes with multiplicity across 256 extra binary observations")
