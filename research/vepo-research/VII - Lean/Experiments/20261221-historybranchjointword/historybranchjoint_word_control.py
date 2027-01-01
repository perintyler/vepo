"""Exercise the specific weighted probes returned by Lean."""
from ast import literal_eval
from historybranchjoint_controls import execute
from historybranchjoint_pair_control import joint,model


def probes(where,nmax):
    code=f"""#eval do
  for n in [:{nmax+1}] do
    for i in List.finRange n do
      IO.println (probe (point i))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in range(1,nmax+1):
        for i in range(n):
            yield n,i,next(rows)
    assert next(rows,None) is None


def run(where,build=False):
    count=0
    for n,i,w in probes(where,7):
        assert w==list(range(2,n+2))+[j+2 for j in range(n) if i!=j]+[n+3]*2
        row=[joint(model(n,s),w) for s in range(2**n)]
        assert row[1<<i][1:]==(1,0)
        assert row.count(row[1<<i])==1
        if n>=2:
            for k in [1,2]:
                assert sum(r[k]==row[1<<i][k] for r in row)>1
        count+=len(row)
    print(count,"joint probe replies")
