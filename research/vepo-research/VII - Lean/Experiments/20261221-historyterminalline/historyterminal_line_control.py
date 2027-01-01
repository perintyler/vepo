"""One emitted endpoint probe, arbitrary forward shortcuts."""
from itertools import combinations
from historyterminal_bit_control import probes,read,subsets
from historyterminal_controls import execute
from ast import literal_eval


def check(where,ids):
    code=f"""#eval do
  let ids : List Nat := {ids}
  IO.println (HistoryTerminal.endpoints (fun i => ids[i]?.getD 999) ids.length)
"""
    [(x,(y,k))]=literal_eval(execute(where,code)[0])
    assert (x,y,k)==(ids[0],ids[-1],len(ids)-2)
    q=(x,y,k)
    chains=probes(where,[q])
    a=list(zip(ids,ids[1:]))
    total=0
    for more in subsets([e for e in combinations(ids,2) if e not in a]):
        assert read(a+more,q,chains)==bool(more)
        total+=1
    return total


def run(where,build=False):
    print(sum(check(where,ids) for ids in [[5,1],[0,3,2],[0,1,2,3,4,5],[9,3,7,1,5,2]]),
          "endpoint comparisons")
