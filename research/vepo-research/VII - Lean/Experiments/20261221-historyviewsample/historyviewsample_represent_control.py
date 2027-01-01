"""Compare samples with a complete domain using isolating budgets."""
from historyviewdiagnose_check_control import literal_eval,intro,product,subsets,full,keys3
from historyviewsample_controls import execute


def coarsens(xs,f,g):
    return all(f[x]!=f[y] or g[x]==g[y] for x,y in product(xs,repeat=2))


def adequate(xs,f,g,m):
    domain=range(len(f))
    t=[a for a in domain if m>>a&1]
    if {f[a] for a in t}!={f[a] for a in xs if m>>a&1}:
        return False
    if not t or not coarsens(xs,f,g):
        return True
    return coarsens(domain,f,g) and (not coarsens(xs,g,f) or
           coarsens(domain,g,f) or len({g[a] for a in t})<=1)


def probes(n):
    slot=[1,1,*([1]*n)]
    deny=[0,0,*([1]*n)]
    large=[n,n,*([1]*n)]
    return [([1,0,*[int(i!=j) for i in range(n)]],deny) for j in range(n)]+[(slot,large),(slot,slot)]


def run(where,build=False):
    code=intro+"""#eval do
  for xs in [[],[0],[1],[0,1],[1,2]] do
    for i in [:2] do
      IO.println (printResult (scan xs (Nat.testBit 3) (item [0,1,0])
        (isolate i) (item [0,1,0]) (limitOf [0,0,1,1])))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert [r[0] for r in rows]==[0,0,2,0,0,2,2,2,0,2]
    print("Missing eligible source representatives cannot be replaced by ineligible aliases")
