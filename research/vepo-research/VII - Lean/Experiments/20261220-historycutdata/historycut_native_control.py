"""Use acquired names in a hidden deletion experiment."""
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
    with tempfile.TemporaryDirectory(prefix="historycut-native-") as folder:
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
    from historycut_reach_control import chains
    from historycut_score_control import probe,answer
    labels=[z,base,b,a,c]
    for detour,(high,low) in enumerate(chains(where)):
        h,g=([(labels[i],labels[j]) for i,j in es] for es in [high,low])
        assert set(h)-set(g)=={(b,a)} and answer(h,[z,base])==(3,base)
        if detour:
            assert answer(g,[z,base])==(4,base)
            ext=probe(z,base)
            assert [answer(e+ext,[9,10]) for e in (h,g)]==[(5,base),(5,5)]
        else:
            assert answer(g,[z,base]) is None
    print("constructed ranks",labels,"deletion",(b,a),"without detour lost reach, with detour changed score")
