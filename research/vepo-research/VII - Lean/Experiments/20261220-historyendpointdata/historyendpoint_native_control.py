"""Place chains over surviving pairs in the acquired graph and a synthetic subdivision."""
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
    from historylosses_tree_control import pre
    from historyendpoint_controls import execute
    from historypairexact_chain_control import emit
    from range_order_control import answer
    from itertools import permutations
    stretch=[e for e in hi if e!=(a,base)]+[(a,20),(20,base)]
    pairs=list(permutations(range(5),2))
    k=max(d for g in (hi,stretch) for i in range(5) for d in distances(g,i).values())
    assert k>=3
    keys=[(x,y,l) for x,y in pairs for l in range(1,2*k+2)]
    chains=dict(zip(keys,emit(where,keys),strict=True))
    src=pre+"""def trial (x y k : Nat) (fs gs : List Nat) : IO Unit := do
  let f := fun l => (fs[l]?.getD 0)==1
  let g := fun l => (gs[l]?.getD 0)==1
  let budget := HistoryEndpoint.minimum k 2 1
  IO.println (play f g [0,2] [1] 0 (HistoryEndpoint.tester k 2 1 budget x y)).1
#eval do
"""
    expected=[]
    for x,y in pairs:
        n,z=answer(hi,[x,y])
        t,w=answer(stretch,[x,y])
        if z!=w or z not in (x,y):
            continue
        if z==x:
            x,y=y,x
        def bits(g):
            return [0]+[int(answer(g+chains[x,y,l],[x,100])[1]==z) for l in range(1,2*k+2)]
        src+=f"  trial {x} {y} {k} {bits(hi)} {bits(stretch)}\n"
        expected.append(int(n==t))
    assert list(map(int,execute(where,src)))==expected
    assert 0<sum(expected)<len(expected)
    print(len(expected),"comparisons with separate omissions on ranked endpoint winners,",sum(expected),"equal prices")
