"""Compare reference tests and withheld-pair adequacy on projected graph replies."""
from historybranchraw_native_control import project
from historyviewcapture_pair_control import execute,passes,scripts,subsets,literal_eval
from historyviewfiber_two_control import view,ranks,pairs


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    ref=[[2,5],[3,5],[2,3,5],[2,3,5,5]]
    candidates=[[ref[i] for i in xs] for xs in subsets(4)]
    key=lambda w:ranks([view(g,[order[i] for i in w]) for g in small])
    keys=list(map(key,ref))
    menus=scripts(keys)
    code=f"""#eval do
  let ref : List (List Nat) := {ref}
  for ws in ({candidates} : List (List (List Nat))) do
    IO.println (HistoryCapture.compare (n:=2) bothBits ref ws).toNat
    IO.println ((List.range 16).map fun m =>
      (HistoryTripleSample.choose false true (fun x : Pattern 2 => Nat.testBit m (HistoryGroupPanel.pack x))
        bothBits ws).map HistoryGroupPanel.pack)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==2*len(candidates)
    for ws,a,row in zip(candidates,rows[::2],rows[1::2],strict=True):
        result=passes(row,menus)
        assert a==(pairs(keys)==pairs(list(map(key,ws))) if ws else False)
        assert a==all(result)==all(x for m,x in enumerate(result) if m.bit_count()==2)
    print("16 projected candidate lists, 96 pair tests and 256 full checks")
