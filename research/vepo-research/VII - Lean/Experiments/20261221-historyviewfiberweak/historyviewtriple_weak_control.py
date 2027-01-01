"""A single legal identifying script does not ensure coordinate refinement."""
from historyviewtriple_test_control import adequate
from historyviewadaptive_paths_control import strategies


def weak(keys):
    xs=[1,3]
    full=(0,1,2,3)
    flat=(0,0,0,0)
    assert all(adequate(xs,f,full,2) for f in [flat,full])
    assert all(adequate(xs,full,g,2) for g in keys)
    assert (0,1,1,1) in keys and not adequate(xs,flat,(0,1,1,1),2)
    print("Both identity legs pass, the directed comparison fails")


def run(where,build=False):
    weak(strategies(0))
