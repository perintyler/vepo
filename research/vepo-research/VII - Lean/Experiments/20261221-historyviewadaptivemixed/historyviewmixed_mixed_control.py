"""Compare all six directed adaptive changes with the two identity requirements."""
from historyviewmixed_controls import execute
from historyviewadaptive_paths_control import literal_eval,strategies,subsets,product,adequate


def check(where,graphs=None,order=None):
    keys=[strategies(i,graphs,order) for i in range(3)]
    for limited in [False,True]:
        code=f"""#eval do
  for m in [:16] do
    let l := {str(limited).lower()}
    IO.println [packedAdaptive 2 false l m,packedAdaptive 2 true l m,
      HistoryAdaptiveReduced.packed 2 false l m,HistoryAdaptiveReduced.packed 2 true l m]
"""
        rows=list(map(literal_eval,execute(where,code)))
        assert len(rows)==16
        for m,(a,b,c,d) in enumerate(rows):
            forward,reverse=[a,a,c],[b,b,d]
            menus=[[p for p in k if not limited or
                    all(p.count(p[x])==1 for x in range(4) if m>>x&1)] for k in keys]
            assert all(menus)
            for xs in subsets(4):
                together=True
                for i,j in product(range(3),repeat=2):
                    if i==j:
                        continue
                    passed=all(adequate(xs,f,g,m) for f,g in product(menus[i],menus[j]))
                    assert passed==(set(forward[i]+reverse[j])<=set(xs)),(limited,i,j,m,xs)
                    together &= passed
                assert together==(set(a)<=set(xs))
    print("3072 directed and 512 simultaneous comparisons")


def run(where,build=False):
    check(where)
