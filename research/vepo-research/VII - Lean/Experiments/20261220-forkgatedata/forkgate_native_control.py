"""Run cumulative threshold packets over all acquired edges."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkgate_controls import execute
from forkgate_member_control import pre, call, check, answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkgate-native-") as folder:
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
    assert answer(hi,[a,b])==(2,base) and answer(hi,[b,c])==(3,base)
    cases=[(ids,base,3,5,g,r) for ids,g in [([a,b],hi),([b,c],hi),
             ([b,c],hi+[(c,base)]),([a,b],hi+[(a,b)])] for r in (False,True)]
    src=pre+"#eval do\n"+"".join(call(*p) for p in cases)
    print(src)
    lines=iter(execute(where,src))
    got=[check(lines,*p) for p in cases]
    assert not list(lines) and got==[True]*2+[False]*2+[True]*2+[False]*2
    print("8 paired-mode traces, native rows acquired, packet execution and changes modeled")
