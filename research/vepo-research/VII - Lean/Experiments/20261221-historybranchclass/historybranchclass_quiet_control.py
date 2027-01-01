"""Extract exact masks even with repeated input sites."""
from historybranchclass_controls import execute
from historybranchword_word_control import model,sites,view,product,signature


def words(n,d):
    for k in range(d+1):
        yield from product(range(n+4),repeat=k)


def group(n,w):
    return sum(1<<j for j in range(n) if j+2 in w) if n+3 in w else 0


def run(where,build=False):
    ws=[list(w) for w in words(3,3)]
    code=f"""#eval do
  let ws : List (List Nat) := {ws}
  for w in ws do
    IO.println (HistoryGroupPanel.pack (extract 3 w))
"""
    rows=list(map(int,execute(where,code)))
    assert rows==[group(3,w) for w in ws]
    assert group(3,[2,2,6,2])==1 and group(3,[2,2])==0
    print(len(rows),"Lean extractions")
