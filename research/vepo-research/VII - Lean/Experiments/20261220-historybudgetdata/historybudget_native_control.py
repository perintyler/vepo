"""Use acquired names in a parent bound comparison."""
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
    with tempfile.TemporaryDirectory(prefix="historybudget-native-") as folder:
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
    from historybudget_controls import execute
    from ast import literal_eval
    pair=[b,c]
    rep=[b,b,c]
    triple=[b,c,z]
    code=f"""def cases : List (Word × Word) :=
  [({pair},{triple}),({rep},{pair}),({pair},{pair})]
#eval do
  for (t,s) in cases do
    for m in [0,1,2,7] do
      IO.println ([0,1,2,7].map fun n => if check 2 m n [t] [s] then 1 else 0)"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==12
    for j,diag in enumerate([[1,0,0,0],[0,1,1,1],[1,1,1,1]]):
        matrix=rows[4*j:4*j+4]
        assert all(len(row)==4 and row==sorted(row,reverse=True) for row in matrix)
        assert all(list(col)==sorted(col) for col in zip(*matrix))
        assert [row[i] for i,row in enumerate(matrix)]==diag
        assert matrix[1][2]==0
    print("48 comparisons on acquired ranks, diagonal loss, gain and constancy")
