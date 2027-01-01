"""Compare the union of the four requirements with raw forward."""
from historyviewall_criterion_control import product,sample


def run(where,build=False):
    results=[sample(where,2,rev,joint) for rev,joint in product([False,True],repeat=2)]
    for a,b,c,d in zip(*results,strict=True):
        assert set(a)==set(a+b+c+d)
    print("16 simultaneous requirements")
