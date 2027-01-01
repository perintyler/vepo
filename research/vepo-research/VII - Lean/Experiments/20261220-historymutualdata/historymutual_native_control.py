"""Apply the mutual-reach rejection test to patterns on acquired ranks."""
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
    from historymutual_controls import execute
    from historymutual_check_control import condition
    from historymutual_center_control import table,answer
    words=[[c,c,a],[b,c,base],[a,b,c,z],[base,base,a,b],[c,b,a,z,base]]
    src=""
    expected=[]
    for w in [[c,a],[base,c,b],[z,z,base]]:
        assert answer(table(w,True),w)!=answer(table(w,False),w)
        for u in words:
            for d in range(4):
                src+=f"#eval candidate {d} {u} {w}\n"
                expected.append(condition(d,u,w))
    assert [x=="true" for x in execute(where,src)]==expected
    assert any(expected) and not all(expected)
    print(len(expected),"ranked comparisons,",expected.count(False),"negative")
