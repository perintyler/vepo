"""Check reduced validation in both directions and between adaptive strategies."""
from historyviewadaptive_paths_control import strategies
from historyviewmixed_controls import execute
from historyviewadaptive_paths_control import product,subsets,literal_eval,adequate


def run(where,build=False):
    keys=strategies(2)
    ident=tuple(range(4))
    for limited,rev in product([False,True],repeat=2):
        code=f"""#eval do
  for m in [:16] do
    IO.println (HistoryAdaptiveReduced.packed 2 {str(rev).lower()} {str(limited).lower()} m)
"""
        rows=list(map(literal_eval,execute(where,code)))
        assert len(rows)==16
        for m,row in enumerate(rows):
            valid=[p for p in keys if not limited or all(p.count(p[x])==1 for x in ident if m>>x&1)]
            for xs in subsets(4):
                pred=set(row)<=set(xs)
                assert pred==all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m) for p in valid)
                if not rev:
                    assert pred==all(adequate(xs,f,g,m) for f,g in product(valid,repeat=2))
    print(len(keys),"adaptive reduced partitions, 1024 identity and 512 ordered-pair decisions")
