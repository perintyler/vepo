"""Use acquired names in a direct-row model of a hidden maximal difference."""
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
    with tempfile.TemporaryDirectory(prefix="historydirect-native-") as folder:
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
    from historydirect_menu_control import examples,observe
    from historyatomic_face_control import matches
    target=[b,c]
    source=[b,b,c]
    _,center,h,g=next(examples(where,[target]))
    assert matches(source,target) and observe(h,source)==observe(g,source)
    assert observe(h,target)[1]!=observe(g,target)[1]
    assert observe(h,target)[2]is None and observe(g,target)[2] is None
    del h[b][c],g[b][c]
    assert observe(h,source)[1]==observe(g,source)[1]
    assert observe(h,source)[2]!=observe(g,source)[2]
    print("acquired labels",target,"raw target exposed, maximal source lost after long route")
