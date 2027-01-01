"""Compare the maximal projection test to existential flip coverage."""
from historybranchcompact_flips_control import execute,inputs,generated
from historybranchsupport_support_control import failures


def run(where,build=False):
    rows=execute(where,generated("(maximal ts).toNat"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        assert int(row)==(not failures(n,d,a))
    print(len(rows),"reduced checks")
