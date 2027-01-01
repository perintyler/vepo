"""Isolate the single-target exception to witnessing a strict merge."""
from historyviewsample_represent_control import execute,intro,literal_eval,adequate


def run(where,build=False):
    code=intro+"""#eval do
  for xs in [[0,1],[0,1,2],[0,1,2,3]] do
    for m in [1,3] do
      IO.println (probe xs [0,1,2,3] [0,1,2,2] [1,1,1,1,1,1] [1,1,1,1,1] m)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert [r[0] for r in rows]==[0,0,0,0,0,3]
    assert [adequate([0,1],list(range(4)),[0,1,2,2],m) for m in (1,3)]==[True,False]
    print("One target class waives reverse mismatch coverage, a second makes it necessary")
