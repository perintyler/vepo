"""Check strict thresholds without recomputing cap-specific projections."""
from ast import literal_eval
from historyold_controls import execute
from historyold_criterion_control import expected
from historyold_decide_control import diagnostic


def run(where,build=False):
    pair=[0,1]
    triple=[0,1,2]
    wide=[0,1,2,3]
    ratio=[1,1,1,0]
    for t,s in [([],[wide]),([pair],[wide]),([pair],[wide,triple]),
                ([pair],[triple,ratio]),([triple],[triple]),([wide],[wide,pair])]:
        z=expected(t,s)
        r=diagnostic(where,t,s)
        assert (None if r is None else 2 if r[0] else len(set(r[1])))==z
        code=f"#eval (List.range 6).map fun k => if good k {t} {s} then 1 else 0"
        seq=literal_eval("".join(execute(where,code)))
        assert seq==[int(z is None or k<z) for k in range(6)]
        print("threshold",z,"diagnostic",r,"decisions",seq)
