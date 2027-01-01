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
    from historyfreshsolve_controls import execute
    from itertools import permutations
    words=list(map(list,permutations([a,b,c,z],3)))
    src=f"""def words : List Word := {words}
#eval do
  for w in words do
    for m in [0,1,4] do
      for n in [0,1,4] do
        IO.println ((minimum 3 m n [w] [w]).getD 99)"""
    lines=execute(where,src)
    from historyfreshsolve_decision_control import want
    it=iter(lines)
    for w in words:
        for m in [0,1,4]:
            for n in [0,1,4]:
                d=int(next(it))
                assert all((d<=x)==want(x,3,m,n,[w],[w]) for x in range(5))
    assert not list(it)
    print(len(lines),"minimum checks on ranked triples")
