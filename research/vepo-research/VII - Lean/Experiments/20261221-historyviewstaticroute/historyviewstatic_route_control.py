"""Generate static classes by intersections of question fibers."""
from historyviewstatic_key_control import collapse,ranks,queries,product
from historyviewfocus_narrow_control import check,ident,subsets


def static(keys):
    return {collapse([tuple(keys[j][i] for j in js) for i in ident],s)
            for js in subsets(len(keys)) for s in ident}


def run(where,build=False):
    for extra in product(range(3),repeat=4):
        keys=queries(False)[:2]+[extra]
        rows=static(keys)
        assert rows==check(keys)[1]
    assert static([(0,0,0,0)])=={(0,0,0,0)}
    print("81 ternary route comparisons and constant control")
