"""Stress both directions by adding an acquisition or a new hit."""
from historybranchsavings_bound_control import saved,extreme
from historybranchsavings_controls import execute
from ast import literal_eval


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [3:10] do
    IO.println ((saved (ends n)).map HistoryGroupPanel.pack)
""")
    count=0
    for n,row in zip(range(3,10),rows,strict=True):
        assert literal_eval(row)==[1<<j for j in range(n)]
        d={0,(1<<n)-1}
        for t in range(1<<n):
            a=d|{t}
            for h in (d,a):
                assert (len(saved(n,h,a))==n)==extreme(n,h,a)
                count+=1
    print(count,"single changes around extreme corpora")
