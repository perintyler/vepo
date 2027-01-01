"""Compare every feasible pair of hidden prices and their shared traces."""
from ast import literal_eval
from historypaired_controls import execute


def runs(where):
    src="""#eval do
  for c in List.range' 1 9 do
    for i in List.range' 2 (2*c-1) do
      for j in List.range' 2 (2*c-1) do
        let q := both (bit i) (bit j)
        let t := HistoryPaired.check c 0 1 2
        IO.println (c,i,j,(readout q t).toNat,trace q t)"""
    return [(c,i,j,a,qs) for c,(i,(j,(a,qs))) in map(literal_eval,execute(where,src))]


def run(where,build=False):
    lines=runs(where)
    assert len(lines)==sum((2*c-1)**2 for c in range(1,10))
    for c,i,j,a,qs in lines:
        assert a==int(i==j) and len(qs)<=(2*c-2).bit_length()
        assert all(1<=q<=2*c+1 for q in qs)
        if not a:
            assert all((i<q-1)==(j<q-1) for q in qs[:-1])
            assert (i<qs[-1]-1)!=(j<qs[-1]-1)
    print(len(lines),"crossed prices and exact stops")
