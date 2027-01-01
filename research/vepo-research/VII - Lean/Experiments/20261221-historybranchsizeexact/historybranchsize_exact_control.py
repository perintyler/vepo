"""Check the stated cost against the exported repair procedures."""
from ast import literal_eval
from historybranchsize_controls import execute
from historybranchsize_cones_control import size


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [:8] do
    for s in HistoryBranchMask.cube n do
      IO.println (totals s)
""")
    expected=[]
    for n in range(8):
        for s in range(1<<n):
            c=size(n,s.bit_count())
            expected.append([n,c,c])
            if s.bit_count()==1:
                assert c-n==2**(n-1)-1
    assert list(map(literal_eval,rows))==expected
    assert size(0,0)==0 and size(3,0)==3 and size(3,1)==6
    print(len(rows),"Lean exact counts")
