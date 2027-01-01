"""Separate guessed labels from verified history classes."""
from keeptrial_controls import execute
from ranked_shape_control import graph


def run(where,build=False):
    ids,xs=[1,3],[0,2,4,5]
    cases=[(xs,graph(ids,5,i)+[(1,1),(4,7),(70,50)],m,i)
           for i in xs for m in [[],[True,True]]]
    cases+=[([4],[],[],None),([4,4],graph(ids,5,4),[],None),
            ([],[],[],None),(xs,[(1,3)],[],None),(xs,[(1,0),(3,6),(6,0)],[],None)]
    src="""def checkGuess (xs : Word) (es : Edges) (mask : List Bool) : IO Unit := do
  let out := replay [1,3] 5 xs 2 commit es mask
  IO.println out.1.1
  IO.println (identify [1,3] 5 xs 2 commit es mask)
#eval do
"""
    for cand,es,mask,_ in cases:
        src+=f"  checkGuess {cand} {es} {str(mask).lower()}\n"
    out=execute(where,src)
    for case,guess,label in zip(cases,out[::2],out[1::2],strict=True):
        i=case[-1]
        assert label==("none" if i is None else f"(some {i})"),(case,guess,label)
        if i is not None:
            assert int(guess)==i
        print(case,"guess",guess,"validated",label)
    assert out[16:18]==["4","none"]
    print("one-class guess rejected, malformed lists rejected, longer common path rejected")
