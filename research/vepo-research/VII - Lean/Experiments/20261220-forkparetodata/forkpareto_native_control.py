"""Inject a longest return into the two-port star selected from a native order."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkpareto_inputs_control import batch
from forkreturn_cut_control import loop
from forkexit_family_control import observe
from forkdual_root_control import member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkpareto-native-") as folder:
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
    xs=[a,b]
    # Include the acquired pair as well as its restriction to the star.
    star=[(x,base) for x in xs]
    assert set(star)<=set(hi)
    tail=loop(xs,base,[c,z],a)
    cases=[(xs,g,5,base,k) for g in [hi,star,tail] for k in [3,4]]
    # Two reserved ranks increase the return to length six.
    long=loop(xs,base,[5,c,z,6],a)
    other=loop(xs,base,[c,z],b)
    cases.extend([(xs,other,5,base,3),(xs,long,7,base,6)])
    results=batch(where,cases)
    # If all ports precede i the effective length horizon is only three.
    missed=lambda y: max(xs)<base or base<y
    assert [r[0] for r in results]==[True,True,True,True,missed(a),False,missed(b),False]
    for (x,g,t,i,k),(ok,ext,w,mx) in zip(cases,results,strict=True):
        if k>=4:
            assert ok==member(x,g,i)
    _,ext,w,mx=results[-1]
    assert len(set(w))==5<len(w)
    assert observe(long+ext,list(dict.fromkeys(w)))[1][1]==base
    print("deduplicated long return missed")
    print("native order and star, tested both rank-dependent returns at 3 and rejection at 4")
