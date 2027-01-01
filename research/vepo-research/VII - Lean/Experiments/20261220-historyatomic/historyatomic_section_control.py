"""Retain precisely one representative of each requested class."""
from historyatomic_controls import execute
from historycover_gap_control import ratio


def run(where,build=False):
    src="""#eval do
  let w : Word := [4,3,4,2,5]
  let f := fun i : Nat => if i==4 || i==3 then 0 else if i=2 then 1 else 2
  IO.println (w.map f)
  IO.println ((w.eraseDups.filter fun i => f i != 2).map f)
  IO.println ((w.eraseDups.filter fun i => i==4 || i==2).map f)
"""
    assert execute(where,src)==["[0, 0, 0, 1, 2]","[0, 0, 1]","[0, 1]"]
    assert not ratio([0,0,1],[0,1])
    print("the entire inverse image distorts the proportions. A section preserves them.")
