"""A suffix becomes visible at the hit and can cause a support failure."""
from historyviewrefine_old_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for i in [:4] do
    for j in [:4] do
      for n in [:3] do
        let t := [acq 0,acq i,use 0]
        let u := [acq 0,acq j,use 0] ++ List.replicate n (acq 1)
        for ws in [coarse,fineMenu] do
          let k := encodeMenu ws
          for d in [1,2,3,4] do
            IO.println [(ViewIndex.marks [t] [u] k d).toNat,
              (ViewInterval.accepts [t] [u] k t cost d).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[[key[i]==key[j] and (n==0 or d==1)]*2 for i in range(4) for j in range(4)
              for n in range(3) for key in ([0,1,2,2],[0,1,2,3]) for d in range(1,5)]
    assert rows==expected
    print(len(rows),"positive support and acceptance pairs")
