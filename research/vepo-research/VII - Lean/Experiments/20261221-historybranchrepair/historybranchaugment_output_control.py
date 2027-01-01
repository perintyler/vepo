"""Read the computed lists on every small ternary corpus."""
from ast import literal_eval
from historybranchaugment_controls import execute
from historybranchaugment_obligation_control import demands


def generated(output):
    return """#eval do
  for n in [:4] do
    for m in [:3^(2^n)] do
      let trace : List (Cache.Event (Pattern n) Unit) := (HistoryBranchMask.cube n).filterMap fun x =>
        let r := m / (3^HistoryGroupPanel.pack x) % 3
        if r == 0 then none else some (.ok x,r == 2)
      let ts := [trace,[(.error (),true)],trace]
      IO.println ("""+output+""")
"""


def inputs():
    for n in range(4):
        cube=range(1<<n)
        for m in range(3**(1<<n)):
            yield n,{x for x in cube if m//3**x%3==2},{x for x in cube if m//3**x%3}


def run(where,build=False):
    rows=execute(where,generated("[false,true].map fun b => (missing b ts).map HistoryGroupPanel.pack"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        assert literal_eval(row)==[sorted(demands(n,d,b)-a) for b in (False,True)]
    print(len(rows),"duplicated corpora with failed hit flags")
