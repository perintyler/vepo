"""Test two views of a partially extracted, disposable Vepo chain and fork."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from walk_choice_control import bundle
from range_audit_control import term
from range_controls import execute


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="range-native-") as folder:
        root=Path(folder)
        fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def resolve(ref):
            r=json.loads(subprocess.check_output(["vepo","read",ref,"marker","--json"],
                          cwd=root,env=env,text=True,timeout=30))
            return r["delta_id"]
        names=list(map(resolve,["base","aa","bb","cc"]))
        ranks=sorted(names)
        assert len(set(names))==4
        ix={v:i for i,v in enumerate(ranks)}
        base,a,b,c=map(ix.get,names)
        with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
            db.execute("BEGIN")
            hi=sorted((ix[z],ix[p]) for z in ranks for p, in db.execute(
                      "select parent_id from delta_parents where delta_id=?",(z,)))
        assert hi==sorted([(c,a),(a,base),(b,base)])
    lo=[e for e in hi if e!=(a,base)]
    full=bundle(hi,[a])[0][1]
    fragment=bundle(lo,[a])[0][1]
    print("ranks",ranks,"full",hi,"missing",(a,base))
    src=f"""example : check {hi} {a} {fragment} = false := by decide +kernel
example : check {lo} {a} {fragment} = true := by decide +kernel
example : check {lo} {a} {full} = false := by decide +kernel
example : robustSheet {lo} {hi} {a} {fragment} = false := by decide +kernel
#eval IO.println ({term(lo,hi,[a,c])})
#eval IO.println ({term(lo,hi,[b,c])})
"""
    print(src)
    out=execute(where,src)
    assert out==["(some true)","(some false)"],out
    print("projected chain and fork",out)
