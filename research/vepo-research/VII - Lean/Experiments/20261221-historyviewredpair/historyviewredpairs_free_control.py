"""Compare exact collision membership under identifying menus."""
from historyviewredpairs_controls import execute
from historyviewtop_peak_control import profiles,product,literal_eval,view,model,adequate


def table(where,n,limited,ms):
    code=f"""#eval do
  for m in ({ms} : List Nat) do
    IO.println (packedReduced {n} {str(limited).lower()} m)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==len(ms)
    return rows


def checkhit(where,menus):
    ms=list(range(256))
    for m,row in zip(ms,table(where,3,True,ms),strict=True):
        hits={x for x in range(8) if m>>x&1}
        allowed=[p for p in menus if all(p.count(p[x])==1 for x in hits)]
        possible={x for x in range(8) if any(p.count(p[x])>1 for p in allowed)}
        assert row==sorted(hits | possible if hits else set())
    print("256 permission subsets checked against all observed width-three collision classes")


def run(where,build=False):
    assert table(where,3,True,[8,128])==[[3,4,5,6,7],[7]]
    assert table(where,3,False,[128])==[list(range(8))]
    print("Checked the extra input 4 and the peak exception")
