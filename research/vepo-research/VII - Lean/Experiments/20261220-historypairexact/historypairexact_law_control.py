"""Exercise every degeneracy and several nontrivial ceilings."""
from historypairexact_controls import execute
from itertools import product


def run(where,build=False):
    src="""#eval do
  for c in List.range 8 do
    for k in List.range 4 do
      for m in List.range 4 do
        for n in List.range 4 do
          IO.println ((minimum c k m n).getD 99)"""
    flags={}
    for line,(c,k,m,n) in zip(execute(where,src),product(range(8),range(4),range(4),range(4)),strict=True):
        d=int(line)
        if min(c,k,n)<=1:
            assert d==0
        elif m<=1:
            assert d==99
        else:
            assert d-1==2*c
        flags[d]=flags.get(d,0)+1
    print("512 minimum results with 99 for absence",flags)
