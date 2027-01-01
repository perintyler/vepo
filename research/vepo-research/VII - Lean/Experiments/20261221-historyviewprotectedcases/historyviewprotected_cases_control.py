"""Independently enumerate the smallest samples for the two legal menus."""
from historyviewprotected_pair_control import literal_eval,execute,adequate,subsets,product


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"#eval sizes false\n#eval sizes true")))
    keys=[[0,1,2,2],[0,1,2,3]]
    expected=[[min(len(l) for l in subsets(4) if adequate(l,f,g,m))
               for f,g in product(keys,repeat=2)] for m in [1,3]]
    assert rows==expected==[[1,3,1,1],[2,4,4,2]]
    print("Exact uniform sample sizes",rows)
