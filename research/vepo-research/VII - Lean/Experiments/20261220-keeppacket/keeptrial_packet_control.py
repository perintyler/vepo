"""Reuse a valid earlier packet at a colliding offset, checking the answer independently."""
from keeptrial_controls import execute
from ranked_shape_control import graph, packet, answer


def run(where,build=False):
    g=graph([1,3],5,4)
    old=packet(1,3,5,3)
    q=packet(3,1,5,2)
    inputs=[5,10]
    cases=[[],[(5,3)],[(90,5)],[(4,4)],old]
    scores=[answer(g+ds+q,inputs) for ds in cases]
    assert scores==[(5,3)]*4+[(3,1)]
    assert answer(g+old+packet(3,1,12,2),[12,17])==(5,3)
    src="""#eval do
  let g := graph [1,3] 5 4
  let old := edges (emit ⟨1,3,3,4⟩ 5)
  let query := fun t => emit ⟨3,1,2,3⟩ t
  IO.println old
  for ds in [[],[(5,3)],[(90,5)],[(4,4)],old] do
    IO.println (observe (g++ds) (query 5))
  IO.println (observe (g++old) (query 12))
"""
    out=execute(where,src)
    assert out==[str(old)]+["true"]*4+["false","true"],out
    print("clean, duplicate, remote, self-loop, reused, fresh",out,"scores",scores)
