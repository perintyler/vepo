"""Read the actual exceptional raw menus at several widths."""
from ast import literal_eval
from historybranchbottom_controls import execute
from historybranchmask_anchor_control import table,model,required,joint,combinations


def edge(n,i):
    return ([[j+2,n+3] for j in range(n) if i!=j]+
            [[i+2,j+2,n+3,n+3] for j in range(n) if i!=j])


def run(where,build=False):
    code="""#eval do
  for n in [:10] do
    for i in List.finRange n do
      IO.println (rawEdge i)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[edge(n,i) for n in range(10) for i in range(n)]
    print(len(rows),"raw menus from Lean")
