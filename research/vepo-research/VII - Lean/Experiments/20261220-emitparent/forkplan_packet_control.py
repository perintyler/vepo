"""Adversarial replies, rank collisions, and a packet with an absent target."""
from forkplan_controls import execute
from ranked_shape_control import graph, packet, answer


def run(where,build=False):
    ids=[1,3]
    g=graph(ids,5,0)
    assert answer(g+packet(3,1,5,2),[5,10])==(5,0)
    wrong=answer(g+packet(3,1,2,2),[2,7])
    assert wrong==(2,3)
    src="""open Envelope.WalkLayers
#eval do
  let act := fun t => emit (Envelope.ForkPlan.compile [1,3] 5 (.cut 3)) t
  for t in [5,2] do
    IO.println (verify (graph [1,3] 5 0) (act t))
  let p := emit (Envelope.ForkPlan.compile [1,3] 5 (.single 2)) 5
  IO.println (verify [] p)
  let tree := program [1,3] 5 [0,2,4,5] 0 0
  IO.println (simulate (fun q => !(reply [1,3] 5 5 q)) tree []).1
  IO.println (simulate (reply [1,3] 5 5) tree [true,true,true,true]).1
"""
    out=execute(where,src)
    print(out)
    assert out[:3]==["(some false)","(some true)","(some false)"]
    assert all(int(x)!=5 for x in out[3:])
    print("fresh vs collision, absent target, wrong bits and excessive erasures",out)
