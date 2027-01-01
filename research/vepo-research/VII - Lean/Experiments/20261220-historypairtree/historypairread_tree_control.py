"""Evaluate actual strategy traces for all scores and both tie orders."""
from ast import literal_eval
from historypairread_controls import execute


def run(where,build=False):
    src="""#eval do
  for c in List.range' 1 16 do
    for (x,y,z) in [(0,1,2),(2,1,0),(0,1,1),(2,1,1)] do
      for n in List.range' (bottom y z) (if z=y then c else 2*c-1) do
        let q := fun l => decide (n+1<l ∨ (n+1=l ∧ z<x))
        let t := strategy c x y z
        IO.println (readout q t,trace q t)"""
    lines=execute(where,src)
    it=iter(lines)
    for c in range(1,17):
        for x,y,z in [(0,1,2),(2,1,0),(0,1,1),(2,1,1)]:
            for n in (range(1,c+1) if z==y else range(2,2*c+1)):
                a,qs=literal_eval(next(it))
                assert a==n and len(qs)<=(2*c-2).bit_length()
                assert all(1<=l<=2*c+1 for l in qs)
                if (c,x,y,z,n)==(3,0,1,2,6):
                    assert qs==[6,7]
    assert not list(it)
    print(len(lines),"strategy traces and all-false endpoint")
