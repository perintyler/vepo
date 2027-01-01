"""Use acquired IDs and edges, with a modeled deletion between hidden IDs."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import emit,answer,distances
from historyatomic_probe_control import separates


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historytips-native-") as folder:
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
    assert set(hi)-set(alt)=={(a,base)}
    assert all(set(distances(g,x))&{b,c}=={x} for x in [b,c] for g in [hi,alt])
    assert answer(hi,[b,c])==(3,base) and answer(alt,[b,c]) is None
    from historyreplay_origin_control import get as long_version
    from historytips_origin_control import get
    from historyreplay_wire_control import replay
    source=[[b,b,b,c]]
    for w in [[a,b,c,z],[a,b,a,c]]:
        row,v=get(where,2,source,[w])
        assert not row[8] and not separates(row[1],row[2],row[0],source[0])
        x,y=replay(row,v)
        assert x[:2]==y[:2] and x[2][1]!=y[2][1]
        old,u=long_version(where,2,source,[w])
        p,q=replay(old,u)
        assert p[:2]==q[:2] and p[2][1]!=q[2][1]
        assert len(set(zip(v,u,strict=True)))==len(set(v))==len(set(u))
        from historytips_controls import execute
        from ast import literal_eval
        code=f"#eval (HistoryReplay.locate {[w]} {v}).map fun o => HistoryReplay.record o {v}"
        raw="\n".join(execute(where,code))
        assert raw.startswith("some (")
        same=literal_eval(raw[5:].replace("true","True").replace("false","False"))
        assert same[:3]==row[:3] and same[4:6]==row[4:6]
        p,q=replay(same,v)
        assert len(same[3])==len(old[3])==len(row[3])+2*len(v)+3
        assert [p[2],q[2]]==[x[2],y[2]]
        print("labels",w,"selected",row[5],"rows",len(old[3]),len(row[3]),"answers",x,y)
