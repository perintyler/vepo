"""Check joint feasibility and the absence of a simultaneous optimum."""
from ast import literal_eval
from historyleast_controls import execute
from historyleast_width_control import dims


def run(where,build=False):
    choices=dims([[0,0,1]],[[0,1,2],[0,0,0,1]])
    assert choices=={(2,4),(3,3)}
    lines=execute(where,"""#eval do
  for k in List.range 5 do
    IO.println ((List.range 7).map fun n => if enough k n src dst then 1 else 0)""")
    assert len(lines)==5
    for k,line in enumerate(lines):
        assert literal_eval(line)==[int(any(b<=k and l<=n for b,l in choices)) for n in range(7)]
    print("35 joint budgets, exact frontier",sorted(choices))
