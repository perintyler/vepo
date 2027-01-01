"""Compare Lean costs against the fraction count and exercise actual plans."""
from historysplit_controls import execute
from historysplit_list_control import ratios


def run(where,build=False):
    src="""open Envelope.HistoryBasis Transcript
#eval do
  for d in List.range 41 do
    let qs := tests d
    let p := plan qs
    let yes := readout (fun _ => false) p
    let n := (trace (fun _ => false) p).length
    if !yes || n != price d then throw (IO.userError "acceptance")
    if !qs.isEmpty && readout (fun _ => true) p then throw (IO.userError "rejection")
    IO.println n
"""
    costs=list(map(int,execute(where,src)))
    assert costs==[len(ratios(d)) for d in range(41)]
    print("prices 0–10",costs[:11],"20",costs[20],"40",costs[40])
