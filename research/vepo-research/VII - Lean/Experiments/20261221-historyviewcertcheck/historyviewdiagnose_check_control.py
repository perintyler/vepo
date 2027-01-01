"""Check every relation, capacity and eligibility combination from the probe control."""
from historyviewdiagnose_split_control import execute,literal_eval,intro,product,validate,fit
from historyviewuniversal_tags_control import keys3
from historyviewbundle_fixed_control import subsets


def full(f,g,c,d,m):
    t=[x for x in range(len(f)) if m>>x&1]
    live=[x for x in t if fit(f,c,[x])]
    if not live:
        return True
    if any(f[i]==f[j] and g[i]!=g[j] for i,j in product(range(len(f)),repeat=2)):
        return False
    if any(g[i]==g[j] and f[i]!=f[j] for i,j in product(range(len(f)),repeat=2)):
        return fit(g,d,live)
    return all(not fit(f,c,l) or fit(g,d,l) for l in subsets(len(f)) if set(l)<=set(t))


def run(where,build=False):
    caps=[[0,4,1,1,1],[1,2,1,2,3],[2,3,1,1,1],[3,4,1,1,1]]
    code=intro+f"""def kset : List (List Nat) := {keys3}
def cset : List (List Nat) := {caps}
#eval do
  for f in kset do
    for g in kset do
      for c in cset do
        for d in cset do
          for m in [:8] do
            IO.println (probe [0,1,2] f g c d m)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    counts=[0]*4
    for f,g,c,d,m in product(keys3,keys3,caps,caps,range(8)):
        r=next(rows)
        validate(r,[0,1,2],f,g,c,d,m)
        assert (r[0]==0)==full(f,g,c,d,m)
        counts[r[0]]+=1
    assert next(rows,None) is None and all(counts)
    print("3200 diagnostics, acceptance, split, load, merge",counts)
