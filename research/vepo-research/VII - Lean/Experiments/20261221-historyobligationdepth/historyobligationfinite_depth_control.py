"""A chain attains the synchronous depth for every size."""
from ast import literal_eval
from historyobligationfinite_controls import execute


def run(where,build=False):
    lines=execute(where,"""#eval do
  for n in [:25] do
    let g := chain n
    IO.println [(sources g).length,(stage g true n).length,(stage g true (n+1)).length]
""")
    for n,line in zip(range(25),lines,strict=True):
        assert literal_eval(line)==[n+1,n,n+1]
    print(len(lines),"depth witnesses")
