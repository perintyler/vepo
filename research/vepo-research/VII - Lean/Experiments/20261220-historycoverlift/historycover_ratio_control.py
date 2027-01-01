"""Cross multiply counts and score vectors. Test permutation and common scaling."""
from itertools import product
from historycover_controls import execute
from historycaps_lift_control import winner


def run(where,build=False):
    src="""#eval do
  for v in ([[0,1,1],[1,0,1,1,0,1],[1,1,0],[1,1,1,0]] : List Word) do
    let u : Word := [1,0,1]
    IO.println ([0,1].all fun i => (v : Word).length*u.count i == u.length*(v : Word).count i)
"""
    assert execute(where,src)==["true","true","true","false"]
    count=0
    for a,b,c,d in product(range(4),repeat=4):
        h={0:{2:a,3:b},1:{2:c,3:d}}
        t,i=winner(h,[1,0,1])
        assert winner(h,[0,1,1])==(t,i)
        assert winner(h,[1,0,1,1,0,1])==(2*t,i)
        count+=1
    print(count,"worlds, unequal counts but identical proportions transfer exact optima")
