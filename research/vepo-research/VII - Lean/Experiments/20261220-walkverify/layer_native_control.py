"""Evaluate a disposable Vepo merge and projected omissions from edge lists alone."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from ast import literal_eval
from layer_replay_control import pre, case, execute
from layer_book_control import proof
from layer_radius_control import simple


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="layer-native-") as folder:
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
    lo=[e for e in hi if e!=(z,b)]
    hidden=[e for e in hi if e!=(z,c)]
    ids=[base,z]
    words=[[a,c],[b,c],[b,b,c],[a,a],[base,z],[z,b,z],[]]
    src=pre+"".join(proof(hi,w) for w in words)
    for i in range(5):
        src+=f"#eval IO.println (generate {hi} {i})\n"
    src+=case(lo,hi,ids)+case(hidden,hi,ids)+case(lo,lo,ids)
    print("ranks",ranks,"full graph",hi,"short branch omitted",lo,"long branch omitted",hidden)
    print(src)
    out=execute(where,src)
    assert len(out)==8
    for i,line in enumerate(out[:5]):
        assert dict(literal_eval(line))==simple(hi,i)
    assert out[5:]==["different","same","same"]
    print(out)
    print("five generated tables, seven kernel observations, three projection tests")
