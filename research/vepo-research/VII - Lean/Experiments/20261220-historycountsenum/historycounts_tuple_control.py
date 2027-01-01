"""Enumerate ordered multiplicities independently via cut positions."""
from ast import literal_eval
from itertools import combinations
from historycounts_controls import execute


def run(where,build=False):
    lines=execute(where,"""#eval do
  for k in List.range 8 do
    for d in List.range 9 do IO.println (tuples k d)""")
    assert len(lines)==72
    for index,line in enumerate(lines):
        k,d=divmod(index,9)
        ts=literal_eval(line)
        expected={tuple(a-b for a,b in zip(xs,(0,)+xs)) for xs in combinations(range(1,d+1),k)}
        assert len(ts)==len(expected) and set(map(tuple,ts))==expected
    print("72 tuple lists, including zero width and insufficient positions")
