"""Recognize a disposable Vepo fork and separate a synthetic long path."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkcap_controls import execute
from ast import literal_eval
from forkcap_cap_control import length
from forkcap_dag_control import acyclic
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkcap-native-") as folder:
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
    ids=[a,b]
    assert answer(hi,ids)==(2,base)
    projected=[(a,base),(b,base)]
    cases=[hi,projected,projected+[(a,c),(c,z),(z,b)],projected+[(base,c),(c,z),(z,b)]]
    assert [acyclic(g) for g in cases]==[True,True,True,False]
    src="#eval do\n"
    for g in cases:
        src+=f"  IO.println ((first {ids} {g} 5 {base}).getD 0)\n"
        src+=f"  IO.println ((distinguish {ids} {g} 5 {base}).getD [])\n"
    out=execute(where,src)
    print("full order",ranks,"edges",hi,"ports",ids,"base",base)
    print(src)
    for j,(g,k,data) in enumerate(zip(cases,out[::2],out[1::2],strict=True)):
        word=literal_eval(data)
        expected=0 if j<2 else j+1+int(base<b)
        assert len(word)==int(k)==expected==(length(g,ids,base) or 0)
        if word:
            assert answer(g,word)!=(expected,base)
        print(g,"first",k,"witness",word)
    print("Three hidden IDs on full graph, two synthetic chains over same rank universe")
