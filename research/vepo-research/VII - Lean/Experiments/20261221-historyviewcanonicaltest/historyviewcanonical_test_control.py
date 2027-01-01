"""Check all sublists of the width-two raw reference against calibration."""
from historyviewcanonical_force_control import execute,words,minimal,model,partition,covers,literal_eval
from historyviewfinite_keys_control import subsets


def run(where,build=False):
    ref=words(where,"rawPool",2)
    req=minimal(where,2,1)
    graphs=[model(2,x) for x in range(4)]
    rows=[partition(graphs,w,1,list(range(6))) for w in ref]
    count=0
    for js in subsets(len(ref)):
        pool=[rows[j] for j in js]
        assert all(covers(pool,p) for p in req)==(set(req)<=set(pool))
        count+=1
    print(count,"raw lists including duplicate coordinate rows")
