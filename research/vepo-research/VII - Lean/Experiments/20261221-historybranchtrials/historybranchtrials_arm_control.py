"""Inspect the parent list of every one-site trial used in the construction."""
from historybranchtrials_controls import execute
from historybranchbias_lists_control import branches,product,choices,append,view,favors
from ast import literal_eval


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [:14] do
    for q in List.finRange n do
      IO.println ((arm q).parents (n+2))
""")
    assert list(map(literal_eval,rows))==[[i,1] for n in range(14) for i in range(2,n+2)]
    print(len(rows),"parent lists")
