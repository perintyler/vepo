"""Compare minimum with independent curves beyond the search bound."""
from historyfreshsolve_decision_control import product,pool,want,execute


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for m in List.range 3 do
    for n in List.range 3 do
      for k in List.range 4 do
        for t in pool do
          for s in pool do
            IO.println ((minimum k m n t s).getD 99)"""
    lines=execute(where,src)
    counts={}
    for line,(m,n,k,t,s) in zip(lines,product(range(3),range(3),range(4),pool,pool),strict=True):
        a=int(line)
        assert a==99 or a<=max((len(set(w)) for w in t),default=0)
        assert [a<=d for d in range(6)]==[want(d,k,m,n,t,s) for d in range(6)]
        counts[a]=counts.get(a,0)+1
    print(len(lines),"minima with 99 for absence",counts)
