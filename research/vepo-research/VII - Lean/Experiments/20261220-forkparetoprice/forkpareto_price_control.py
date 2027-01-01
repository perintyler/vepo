"""Cross the two budget boundaries independently and check refusal versus rejection."""
from forkpareto_inputs_control import execute


def run(where,build=False):
    ids=[2,4,6]
    src="""#eval do
  let xs : Word := [2,4,6]
  for i in [1,3,5,7] do
    for k in [2,3,4,5,6,7] do
      for d in [5,6,7,8] do
        for n in List.range 20 do
          let p := ForkPareto.offer xs 9 i k d n
          IO.println (p.map fun (t : Envelope.EmitGraph.Packet) => (t.inputs.eraseDups.length,t.inputs.length))
"""
    expected=[]
    for i in [1,3,5,7]:
        for k in [2,3,4,5,6,7]:
            for d in [5,6,7,8]:
                for n in range(20):
                    if d==6:
                        a=6
                        b=max(6,3*(k-2)+sum(x>i for x in ids))
                    else:
                        b=3+max(3,k-int(i>6))
                        a=6+int(b>6)
                    expected.append(f"(some ({a}, {b}))" if d>=a and n>=b else "none")
    assert execute(where,src)==expected
    src="""#eval do
  let xs : Word := [2,4,6]
  let g : Edges := [(2,3),(4,3),(6,3)]
  for d in [5,6,7] do
    for n in [8,9,14] do
      for es in [g,g++[(2,0),(0,1),(1,5),(5,7),(7,8),(8,6)]] do
        IO.println (ForkPareto.run xs 9 3 6 d n es)
"""
    assert execute(where,src)==["none"]*10+["(some true)","(some false)"]+["none"]*2+["(some true)","(some false)"]*2
    print(len(expected),"offers and 18 three-way answers")
