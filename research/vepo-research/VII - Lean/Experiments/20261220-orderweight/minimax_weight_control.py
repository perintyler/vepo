"""Compare greedy ordered placement with an independent interval recurrence."""
from ast import literal_eval
from itertools import product
from minimax_controls import execute
from minimax_order_control import best


def put(sizes):
    x=0
    for n in sizes:
        if n:
            w=1<<(n-1)
            x+=(-x)%w+w
    return x


def run(where,build=False):
    src="""def vectors : Nat → List Word
  | 0 => [[]]
  | n+1 => (List.range 4).flatMap fun a => (vectors n).map (a :: ·)
#eval do
  for k in List.range 6 do
    IO.println ((vectors k).map (finish 0))
"""
    out=execute(where,src)
    assert len(out)==6
    checked=gaps=0
    for m,line in enumerate(out):
        for sizes,x in zip(product(range(4),repeat=m),literal_eval(line),strict=True):
            ys=tuple(n for n in sizes if n)
            assert x==put(sizes)
            assert max(0,x-1).bit_length()==best(ys)
            bare=sum(1<<(n-1) for n in ys)
            assert bare<=x
            gaps+=int(max(0,bare-1).bit_length()<best(ys))
            checked+=1
    assert gaps and put([1,2,1])==5 and put([2,1,1])==4
    print(checked,"ordered placements,",gaps,"where the unaligned sum understates depth")
