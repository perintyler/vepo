"""Compare intermediate costs and check the first reversal."""
from ast import literal_eval
from historycounts_controls import execute
from historykcost_profile_control import required


def run(where,build=False):
    rows=execute(where,"""#eval do
  for d in List.range 11 do IO.println ((List.range (d+2)).map fun k => price k d)""")
    assert len(rows)==11
    rises=[]
    for d,line in enumerate(rows):
        costs=literal_eval(line)
        assert costs==[len(required(k,d)) for k in range(d+2)]
        rises.extend((d,k) for k in range(2,d-1) if costs[k]<costs[k+1])
        print(d,costs)
    assert rises[0]==(7,2) and literal_eval(rows[7])[2:5]==[8,9,6]
