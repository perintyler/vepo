"""Independent splitting can spend more distinct positions than the question."""
from itertools import product
from historycaps_controls import execute


def run(where,build=False):
    w=[4,5,4]
    entry={4:[0,1],5:[2]}
    rows=[(0,0,1),(1,0,1),(2,0,1)]
    splits=list(product(*(entry[x] for x in w)))
    assert all(sum(rows[i][2]+1 for i in v)==6 for v in splits)
    assert max(map(lambda v:len(set(v)),splits))==3>len(set(w))
    src="""#eval do
  let w : Word := [4,5,4]
  for i in [0,1] do
    let v := w.map fun x => if x=4 then i else 2
    IO.println (v,v.eraseDups)
"""
    assert execute(where,src)==["([0, 2, 0], [0, 2])","([1, 2, 1], [1, 2])"]
    print(len(splits),"shortest splits, two consistent and two over budget")
