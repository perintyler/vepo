"""Proportional images of bounded distinct-ID words."""
from historyinfinite_controls import execute
from historyinterface_cap_control import profile


def run(where,build=False):
    words=[[0]*a+[1]*b for a in range(1,5) for b in range(1,5)]
    src=f"""def words : List Word := {words}
#eval do
  for w in words do
    for n in List.range 7 do
      IO.println (HistorySolver.supplies (List.range n) w)"""
    it=iter(execute(where,src))
    for w in words:
        for n in range(7):
            assert (next(it)=="true")==(sum(profile(w))<=n)
    assert not list(it)
    print("112 distinct-source profile comparisons")
