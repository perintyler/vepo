"""Test all subsets around the sharp cardinality threshold."""
from historyviewbatch_single_control import subsets,execute,family


def run(where,build=False):
    count=0
    for n in range(4):
        keys=list(range(n+1))
        code=family(keys)+f"""#eval do
  for xs in groups do
    IO.println (testAny [suppliedT] (extensions xs) id suppliedT (room {n})).toNat
"""
        rows=list(map(int,execute(where,code)))
        assert rows==[len(xs)<=n for xs in subsets(keys)]
        count+=len(rows)
    print(count,"sharp subsets for entry counts zero through three")
