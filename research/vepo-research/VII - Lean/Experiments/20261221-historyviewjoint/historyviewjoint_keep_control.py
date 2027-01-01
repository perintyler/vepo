"""Check fixed-depth stability and one concrete paced resident sequence."""
from ast import literal_eval
from historyviewjoint_controls import execute


def run(where,build=False):
    code="""#eval do
  let k := HistoryGroupPanel.pack (m:=1)
  let c := SingletonTrace.enough
  for us in [[],[hotT],[badHit],[hotT,fill]] do
    for d in [:4] do
      for b in [:2] do
        let cap := ViewBatch.room b
        let test := fun bs => (ViewInterval.accepts [coldT] bs k coldT cap d).toNat
        IO.println [test us,test (us++[fill]),test (us++[fill,fill])]
  let p := ViewShared.joint [hotT] [] k hotT c
  let g := ViewShared.select [hotT] k hotT (fun q _ => 2-q.length)
  for t in [hotT,fill] do
    IO.println ((List.range (t.length+1)).map fun i => p (g (t.take i) (t.drop i)))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==34 and all(x==y==z for x,y,z in rows[:-2])
    assert rows[-2:]==[[[],[0],[]],[[],[]]]
    print("32 depth and budget comparisons and two scheduled traces")
