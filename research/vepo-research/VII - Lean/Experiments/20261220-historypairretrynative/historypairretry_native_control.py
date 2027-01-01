"""Place chains over surviving pairs in the acquired graph and a synthetic deletion."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import distances
from historyboth_entry_control import view


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyinfinite-native-") as folder:
        root=Path(folder)
        fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def resolve(ref):
            r=json.loads(subprocess.check_output(["vepo","read",ref,"marker","--json"],
                          cwd=root,env=env,text=True,timeout=30))
            return r["delta_id"]
        names=list(map(resolve,["base","aa","bb","cc","bc"]))
        ranks=sorted(names)
        assert len(set(names))==5
        ix={v:i for i,v in enumerate(ranks)}
        base,a,b,c,z=map(ix.get,names)
        with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
            db.execute("BEGIN")
            hi=sorted((ix[node],ix[p]) for node in ranks for p, in db.execute(
                      "select parent_id from delta_parents where delta_id=?",(node,)))
        assert hi==sorted([(c,a),(a,base),(b,base),(z,b),(z,c)])
    print("full order",ranks,"edges",hi,"base",base)
    alt=[e for e in hi if e!=(a,base)]
    assert base in distances(hi,c) and base not in distances(alt,c)
    assert view(hi,[c,base])!=view(alt,[c,base])
    from historypairretry_safe_control import execute,pre
    from historypairexact_chain_control import emit
    from itertools import permutations
    from range_order_control import answer
    src=pre+"""def trial (x y z k : Nat) (bits : List Nat) : IO Unit := do
  let q := fun l => (bits[l]?.getD 0)==1
  let t := attempt k (attempts k 2) x y z
  IO.println (play q [0,2] 0 t).1
#eval do
"""
    expected=[]
    for g in [hi,alt]:
        k=max(d for x in range(5) for d in distances(g,x).values())
        keys=[(x,y,l) for x,y in permutations(range(5),2) for l in range(1,2*k+2)]
        chains=dict(zip(keys,emit(where,keys),strict=True))
        for x,y in permutations(range(5),2):
            old=answer(g,[x,y])
            if old is None:
                continue
            n,z=old
            if z==x:
                x,y=y,x
            bits=[0]+[int(answer(g+chains[x,y,l],[x,100])[1]==z) for l in range(1,2*k+2)]
            src+=f"  trial {x} {y} {z} {k} {bits}\n"
            expected.append(n)
    assert len(expected)==32 and list(map(int,execute(where,src)))==expected
    print("32 prices on ranked graphs with attempts 0 and 2 erased if reached")
