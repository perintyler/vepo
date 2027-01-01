"""Every old winning ID agrees, while the mixed totals diverge."""
from itertools import product
from range_order_control import answer
from forkgate_controls import execute


def run(where,build=False):
    a=[(1,0),(2,0)]
    b=[(1,0),(2,3),(3,0)]
    words=[list(w) for n in range(2,8) for w in product([1,2],repeat=n)]
    src=f"""#eval do
  for w in {words[:28]} do
    for g in [straight,detour] do
      IO.println (outcome g w)
      IO.println (Panel.bit g (ForkGate.cut 0 w))
"""
    expected=[]
    for w in words:
        x,y=answer(a,w),answer(b,w)
        assert x[1]==y[1]
        if len(set(w))==2:
            assert x==(len(w),0) and y==(len(w)+w.count(2),0)
        for m,i in (x,y):
            expected.extend([f"(some ({i}, {m}))",str(i==0 and m<=len(w)).lower()])
    assert execute(where,src)==expected[:112]
    print(len(words),"pairs scored, 28 pairs checked in Lean, old ID tie, mixed cost differs")
