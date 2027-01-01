"""Preview zero, one old path and one substitution with a terminal hit."""
from historyviewrefine_old_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for i in [:4] do
    for j in [:4] do
      for target in [:2] do
        let t := [acq target,acq i,use target]
        let u := [acq target,acq j,use target]
        for ws in [coarse,fineMenu] do
          let k := encodeMenu ws
          IO.println [(ViewInterval.accepts [t] [u] k t cost 0).toNat,
            (ViewIndex.marks [t] [u] k 0).toNat,(ViewFirst.testAny [t] [u] k t cost).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[[key[i]==key[j]]*3 for i in range(4) for j in range(4) for target in range(2)
              for key in ([0,1,2,2],[0,1,2,3])]
    assert rows==expected
    print(len(rows),"zero, support and any-depth triples")
