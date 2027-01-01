"""Check all source and target script partitions and both directions against identity."""
from historyviewadaptive_paths_control import strategies,subsets,product,literal_eval,adequate,execute


def compare(where,keys,cmd="packedAdaptive"):
    ident=tuple(range(4))
    for limited in [False,True]:
        for rev in [False,True]:
            code=f"""#eval do
  for m in [:16] do
    IO.println ({cmd} 2 {str(rev).lower()} {str(limited).lower()} m)
"""
            rows=list(map(literal_eval,execute(where,code)))
            assert len(rows)==16
            for m,row in enumerate(rows):
                valid=[p for p in keys if not limited or
                       all(p.count(p[x])==1 for x in ident if m>>x&1)]
                assert ident in valid
                for xs in subsets(4):
                    pred=set(row)<=set(xs)
                    assert pred==all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m)
                                     for p in valid)
                    if not rev:
                        assert pred==all(adequate(xs,f,g,m) for f,g in product(valid,repeat=2))
    print(len(keys),"adaptive partitions, 1024 identity and 512 ordered-pair decisions")


def run(where,build=False):
    compare(where,strategies(1))
