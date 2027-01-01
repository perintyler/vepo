"""Check representatives for repeated inputs, partial eligibility and high costs."""
from historyviewdiagnose_split_control import execute,literal_eval,product,intro,fit


def run(where,build=False):
    code=intro+"""#eval do
  for m in [:8] do
    for b in [:4] do
      for xs in [[0,1,2],[1,0,1,2,0],[0,2],[]] do
        IO.println (catalog xs (Nat.testBit m) id (limitOf [1,b,1,2,3]) (item [0,0,1]))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for m,b,xs in product(range(8),range(4),[[0,1,2],[1,0,1,2,0],[0,2],[]]):
        l=next(rows)
        g=[0,0,1]
        live={x for x in xs if m>>x&1 and fit([0,1,2],[1,b,1,2,3],[x])}
        assert set(l)<=live and {g[x] for x in l}=={g[x] for x in live}
        assert len(l)==len({g[x] for x in l})
    assert next(rows,None) is None
    print("128 representative lists")
