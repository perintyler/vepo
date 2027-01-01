"""One-question tests versus all classes obtainable by intersection."""
from historyviewtriple_select_control import queries,product,subsets,literal_eval
from historyviewbasis_controls import execute


def cell(r,s):
    return frozenset(x for x in range(4) if r[x]==r[s])


def classes(keys):
    out={frozenset(range(4))}
    for k in keys:
        out.update({c&cell(k,s) for c in out for s in c})
    return out


def test(ref,pool):
    return all(any(cell(w,s)<=cell(v,s) and v[s]!=v[z] for v in pool)
               for w in ref for s,z in product(range(4),repeat=2) if w[s]!=w[z])


def run(where,build=False):
    for k in product(range(3),repeat=4):
        ref=queries(False)[:2]+[k]
        for js in subsets(3):
            pool=[ref[j] for j in js]
            assert test(ref,pool)==(classes(pool)==classes(ref))
    print("648 comparisons with intersection closure")
