"""A family realizing every sum and reaching the information lower bound."""
from historypairread_controls import execute
from ast import literal_eval


def run(where,build=False):
    src="""#eval do
  for c in List.range' 1 32 do
    let t := strategy c 0 1 2
    IO.println (depth c, (List.range' 2 (2*c-1)).map fun n => (trace (bit n) t).length)"""
    for c,line in zip(range(1,33),execute(where,src),strict=True):
        d,counts=literal_eval(line)
        assert len(counts)==2*c-1 and max(counts)==d==(2*c-2).bit_length()
        assert sum(2**(d-a) for a in counts)==2**d
    print("32 ceilings attain the bit bound with complete leaf counts")
