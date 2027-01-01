"""Verify the word realization and compute reduced collision constraints."""
from itertools import combinations
from ast import literal_eval
from historybranchhierarchy_controls import execute
from historybranchjoint_pair_control import joint,model


def constraints(n,order,graphs):
    pairs=list(combinations(range(1<<n),2))
    result={p:set(pairs) for p in pairs}
    for g in range(1<<n):
        w=[order[n+3]]+[order[i+2] for i in range(n) if g>>i&1]
        row=[joint(h,w)[2] for h in graphs]
        same={(a,b) for a,b in pairs if row[a]==row[b]}
        assert same=={(a,b) for a,b in pairs if bool(g&a)==bool(g&b)}
        for p in same:
            result[p]&=same
    return result


def run(where,build=False):
    code="""#eval do
  for n in [:8] do
    let ws := words (HistoryBranchMask.cube n)
    IO.println (ws.map fun w => HistoryGroupPanel.pack (HistoryBranchClass.extract n w))
"""
    assert list(map(literal_eval,execute(where,code)))==[list(range(1<<n)) for n in range(8)]
    for n in range(4):
        constraints(n,list(range(n+4)),[model(n,s) for s in range(1<<n)])
    print("255 group realizations and 15 direct graph partitions")
