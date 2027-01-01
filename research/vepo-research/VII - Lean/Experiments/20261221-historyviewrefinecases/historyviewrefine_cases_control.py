"""Compare the mask partition from raw graph winners to Lean's codes."""
from historyviewrefine_old_control import execute,literal_eval
from historybranchword_word_control import model,view


def check(where,graphs,order):
    code="""#eval do
  for ws in [coarse,fineMenu] do
    IO.println ((List.range 4).map fun i => (encodeMenu ws (bits i)).map Bool.toNat)
    IO.println (scanBoth ws)
    IO.println ((acceptsBoth ws).map Bool.toNat)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for ws in ([[3,5],[2,3,5]],[[3,5],[2,3,5],[2,5]]):
        raw=[[view(g,[order[x] for x in w])[1] for w in ws] for g in graphs]
        keys=next(rows)
        assert len(keys)==4 and all((a==b)==(x==y)
            for a,x in zip(raw,keys) for b,y in zip(raw,keys))
        assert raw.count(raw[0])==raw.count(raw[1])==1
        same=raw[2]==raw[3]
        assert same==(len(ws)==2)
        expected=[list(range(4)) if same else [],[] if same else [1],
                  list(range(2 if same else 1,5))]
        assert next(rows)==expected and next(rows)==list(map(bool,expected))
    assert next(rows,None) is None
    print("Two winner partitions, six scans and six faithful decisions")


def run(where,build=False):
    check(where,[model(2,i) for i in range(4)],list(range(6)))
