"""Check both directed least selectors against independent adaptive decisions."""
from historyviewtriple_test_control import queries,execute,product,literal_eval,adequate,subsets
from historyviewadaptive_paths_control import ranks
from functools import lru_cache


def scripts(keys):
    @lru_cache(None)
    def solve(cell):
        out={(cell,)}
        for k in keys:
            children=[tuple(x for x in cell if k[x]==a) for a in sorted({k[x] for x in cell})]
            if len(children)>1:
                for choices in product(*(solve(child) for child in children)):
                    out.add(tuple(sorted(sum(choices,()))))
        return out
    return {ranks([next(g for g in row if i in g) for i in range(4)]) for row in solve((0,1,2,3))}


def run(where,build=False):
    for e,limited in product([False,True],repeat=2):
        a,b=map(scripts,[queries(e),queries(not e)])
        code=f"""#eval do
  for m in [:16] do
    let ok := fun x : Pattern 2 => Nat.testBit m (HistoryGroupPanel.pack x)
    IO.println ((jointList {str(limited).lower()} ok (extra {str(e).lower()}) probes
      (extra {str(not e).lower()}) probes).map HistoryGroupPanel.pack)
"""
        rows=list(map(literal_eval,execute(where,code)))
        assert len(rows)==16
        for m,row in enumerate(rows):
            valid=lambda k: not limited or all(k.count(k[x])==1 for x in range(4) if m>>x&1)
            for xs in subsets(4):
                good=all(adequate(xs,f,g,m) for f,g in product(a,b) if valid(f) and valid(g))
                assert good==(set(row)<=set(xs)),(e,limited,m,row,xs)
    print("1024 finite directed selector checks")
