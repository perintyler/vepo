"""Walk both Lean trees, branching over all legal fault placements."""
from historyfault_controls import execute


def run(where,build=False):
    source="""def walks (r : Word → Bool) : Tree Word → Nat → Nat → List (Bool × List Word)
  | .stop x,_,_ => [(x,[])]
  | .ask w go,f,e =>
    let yes := walks r (go (some (r w))) f e
    let no := if f=0 then [] else walks r (go (some (!r w))) (f-1) e
    let lost := if e=0 then [] else walks r (go none) f (e-1)
    (yes ++ no ++ lost).map fun (x,ws) => (x,w::ws)
#eval do
  for p in List.range 4 do
    let S : List Word := (List.range p).map fun i => [0,1] ++ List.replicate (i+1) 0
    for f in [0,1] do
      for e in [0,1] do
        let mut longest := 0
        let mut count := 0
        for k in List.range (2^p) do
          let r := fun w : Word => Nat.testBit k (w.length-3)
          let ok := k+1==2^p
          let xs := walks r (strategy S f e) f e
          let ys := walks r (batch f e S true) f e
          for elem in xs do
            let (v,h) : Bool × List Word := elem
            if v != ok then throw (IO.userError "adaptive decision")
            longest := max longest (List.length h)
          for elem in ys do
            let (v,h) : Bool × List Word := elem
            if v != ok || h != pack f e S || h.length != fixedPrice p f e then
              throw (IO.userError "fixed decision or schedule")
          count := count+xs.length+ys.length
        IO.println (p,f,e,longest,count)
"""
    rows=execute(where,source)
    assert len(rows)==16
    total=0
    for row in rows:
        p,f,e,longest,count=map(int,row.replace("(","").replace(")","").split(","))
        assert longest==(p*(f+1)+f+e if p else 0)
        total+=count
    print(total,"legal transcripts on both trees, p up to three, f and e up to one")
