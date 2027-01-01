"""Compare the three executable additions on the same input with independent set arithmetic."""
from historybranchaugment_output_control import generated,inputs,literal_eval
from historybranchhierarchy_controls import execute
from historybranchhierarchy_hierarchy_control import reduced,demands


def expected(n,d,a):
    return [reduced(n,d,a)]+[demands(n,d,b)-a for b in (False,True)]


def run(where,build=False):
    rows=execute(where,generated("results ts"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        assert literal_eval(row)==list(map(sorted,expected(n,d,a)))
    print(len(rows),"repair triples")
