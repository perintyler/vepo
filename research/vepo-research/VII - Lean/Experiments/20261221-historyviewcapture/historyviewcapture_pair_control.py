"""Test the candidate's own selection for all pairs of withheld inputs."""
from historyviewcapture_controls import execute
from historyviewtriple_select_control import scripts,queries,subsets,literal_eval,adequate,product


def selected(where,bits):
    code=f"""#eval do
  for ws in ({bits} : List (List (List Nat))) do
    IO.println ((List.range 16).map fun m =>
      (HistoryTripleSample.choose false true (fun x => Nat.testBit m (HistoryGroupPanel.pack x))
        (extra true) ws).map HistoryGroupPanel.pack)
"""
    return list(map(literal_eval,execute(where,code)))


def data(where):
    lists=[[2,5],[3,5],[]]
    return selected(where,[[lists[j] for j in xs] for xs in subsets(3)])


def passes(rows,keys):
    ident=tuple(range(4))
    return [all(adequate(xs,p,ident,m) for p in keys if
                all(p.count(p[x])==1 for x in ident if m>>x&1)) for m,xs in enumerate(rows)]


def run(where,build=False):
    menus=scripts(queries(True))
    rows=data(where)
    assert len(rows)==8
    for row in rows:
        results=passes(row,menus)
        assert all(results)==all(r for m,r in enumerate(results) if m.bit_count()==2)
    print("48 two-withheld checks compared with 128 full judgments")
