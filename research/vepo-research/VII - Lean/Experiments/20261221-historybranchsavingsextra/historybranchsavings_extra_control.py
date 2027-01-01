"""Locate every element of the saving set, including degenerate widths."""
from historybranchsavings_credit_control import cases,demands
from historybranchsavings_controls import execute
from historybranchaugment_output_control import generated,inputs,literal_eval


def saved(n,d,a):
    return demands(n,d,True)-a-demands(n,d,False)


def run(where,build=False):
    rows=execute(where,generated("(saved ts).map HistoryGroupPanel.pack"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        s=saved(n,d,a)
        assert literal_eval(row)==sorted(s)
        if 0 in d:
            assert all(x.bit_count()==1 for x in s)
        else:
            assert s<={0}
    print(len(rows),"Lean savings lists")
