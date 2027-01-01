"""Check coverage by distinct acquisitions and include a duplicate-count trap."""
from historybranchcompact_controls import execute
from historybranchaugment_output_control import inputs,generated,literal_eval


def run(where,build=False):
    code=generated("(Cache.Numbering.hits ts).map fun s => (covered (Cache.Support.entries ts) s).toNat")
    rows=execute(where,code)
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        def cover(s):
            return all(t in a or not (s&~t and t&~s) for t in range(1<<n))
        assert literal_eval(row)==list(map(cover,sorted(d)))*2
    # For 1, the three incomparable masks are 2, 4 and 6. Repeating 2 cannot replace 6.
    bad=[2,2,4]
    assert len(bad)==3 and len(set(bad))==2
    code="""#eval do
  let xs : List (Pattern 3) := ([2,2,4] : List Nat).map fun (x : Nat) (i : Fin 3) => x.testBit i.val
  IO.println (covered xs (fun i => decide (i.val = 0)))
"""
    assert execute(where,code)==["false"]
    print(len(rows),"coverage rows and one duplicate trap")
