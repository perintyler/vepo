"""Compare raw assignments with attainable totals of class counts."""
from itertools import combinations_with_replacement
from historysingle_controls import execute


def possible(w):
    ids=set(w)
    sums={0}
    for x in ids:
        sums|={t+w.count(x) for t in sums}
    return any(len(ids)*t==len(w) for t in sums)


def run(where,build=False):
    words=[[i for i,n in enumerate(p) for _ in range(n)]
           for r in range(3,6) for p in combinations_with_replacement(range(1,5),r)]
    code=f"""def words : List Word := {words}
#eval do
  for w in words do
    IO.println (realizes w (probe (HistoryWidth.width w)))"""
    stronger=0
    for row,w in zip(execute(where,code),words,strict=True):
        ok=possible(w)
        assert (row=="true")==ok,(row,w)
        stronger+=int(not ok and len(w)%len(set(w))==0)
    assert stronger>0
    print(len(words),"raw decisions,",stronger,"misses despite divisible length")
