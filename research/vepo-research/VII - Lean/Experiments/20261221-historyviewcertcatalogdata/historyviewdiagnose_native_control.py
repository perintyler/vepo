"""Check failure evidence for projected key changes in both directions."""
from historyviewdiagnose_check_control import execute,literal_eval,intro,product,validate,full
from historybranchraw_native_control import project
from historybranchword_word_control import view


def run(where,build=False):
    order,graphs=project()
    keys=[]
    for ws in [[],[[2,6]],[[3,6],[4,6]],[[2,6],[3,6],[4,6]]]:
        obs=[[view(g,[order[x] for x in w])[1] for w in ws] for g in graphs]
        keys.append([obs.index(o) for o in obs])
    assert [len(set(k)) for k in keys]==[1,2,4,8]
    caps=[[n,8,*([1]*8)] for n in [1,2,4,8]]
    code=intro+f"""def rawRows : List (List Nat) := {keys}
def budgets : List (List Nat) := {caps}
#eval do
  for f in rawRows do
    for g in rawRows do
      for c in budgets do
        for d in budgets do
          IO.println (probe (List.range 8) f g c d 255)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    counts=[0]*4
    for f,g,c,d in product(keys,keys,caps,caps):
        r=next(rows)
        validate(r,range(8),f,g,c,d,255)
        assert (r[0]==0)==full(f,g,c,d,255)
        counts[r[0]]+=1
    assert next(rows,None) is None and all(counts)
    print("256 projected diagnostics, acceptance, split, load, merge",counts)
