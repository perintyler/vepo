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
    with tempfile.TemporaryDirectory(prefix="historyline-native-") as folder:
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
    from historytips_origin_control import get as short
    from historyline_link_control import get
    from historyreplay_wire_control import replay
    source=[[b,b,b,c]]
    for w in [[a,b,c,z],[a,b,a,c]]:
        row,v=get(where,2,source,[w])
        assert not row[8] and not separates(row[1],row[2],row[0],source[0])
        x,y=replay(row,v)
        assert x[:2]==y[:2] and x[2][1]!=y[2][1]
        other,u=short(where,2,source,[w])
        assert other[:3]==row[:3] and other[4:]==row[4:] and u==v
        p,q=replay(other,u)
        shift=len(set(w)-set(row[5]))
        for first,second in [(x,p),(y,q)]:
            assert first[2]==(second[2][0]+shift,second[2][1])
        print("labels",w,"selected",row[5],"added cost",shift,"answers",x,y)
    from itertools import permutations
    from forkexit_family_control import observe
    row,v=get(where,2,[[a,b]],[[a,b,c]])
    ids,g,h,rows,w,u,q,r,full,center=row
    x,y=replay(row,v)
    assert full and x[1][1]!=y[1][1]
    for order in permutations(ids+q,3):
        assert observe(g,order)==observe(h,order)
    print("rank triple",w,"zero parents agree, one parent changes",x[1],y[1])
