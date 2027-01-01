"""Check returned aliases against mandatory masks and distinguish incomplete reports."""
from historyviewfaith_need_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for i in [1,2,3,4,5,8] do
    for b in [:5] do
      let xs := (HistoryBranchRepair.solve (some true) [oldT] b).2
      let k := fun x : Fin 3 → Bool => HistoryGroupPanel.pack x % i
      let c := HistoryFaithRepair.clash [oldT] k xs
      IO.println [xs.map HistoryGroupPanel.pack,
        (c.map (fun (v : (Fin 3 → Bool) × (Fin 3 → Bool)) => [HistoryGroupPanel.pack v.1,HistoryGroupPanel.pack v.2])).getD []]
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for i in [1,2,3,4,5,8]:
        for b in range(5):
            xs,p=next(rows)
            assert all(x in [1,2,4] for x in xs)
            collision=next((x for x in xs if x%i==0),None)
            assert p==([] if collision is None else [0,collision])
    assert next(rows,None) is None
    print("30 collision diagnostics across repair budgets")
