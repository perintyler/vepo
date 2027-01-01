"""Extend an acquired DAG to a line by one synthetic edge."""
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
    from historyfrontiertags_tags_control import code,answers
    from historyfrontier_verify_control import plan,raw,answer
    graphs=[hi,hi+[(z,a)],hi+[(c,base)],hi+[(z,a),(c,base)]]
    words=[[z,a],[c,base],[z,a,a]]
    refs=[answer(hi,w) for w in words]
    steps=plan(where,sorted(set(refs)))
    groups=[{0},{1,2}]
    tags=(None,"failed")
    keys=[]
    for i,g in enumerate(graphs):
        passed={x for x,(w,v) in enumerate(zip(words,refs,strict=True))
                if all(raw(g,w,q) for q in steps[v])}
        k=code(groups,tags,passed)
        assert answers(groups,*k)==answers(groups,tags,passed)
        keys.append(k)
    assert keys[0]==keys[2] and keys[0]!=keys[1] and keys[0]!=keys[3]
    assert answer(graphs[2],words[1])!=refs[1]
    def matches(t):
        return all((keys[x]==keys[0])==(x==0) for x in t if x is not None)
    assert matches([0,1,None,3,1]) and matches([])
    assert not matches([0,1,2,3,1])
    print("one omitted ranked variant hides a failed reference query, ordinary tags still decode")
    from historycorpusrecode_transfer_control import merges
    from historycorpusrecode_demand_control import feasible
    ts=[[(2,False),(0,True)],[(0,False),(0,True)]]
    surrogate=(0,1,0,2)
    assert merges(ts,keys,surrogate) and merges(ts,surrogate,keys)
    assert feasible(ts,surrogate,3,(1,1,(1,8,9)))
    assert not matches([2,0])
    assert matches([0,0]) and feasible(ts[1:],surrogate,3,(1,1,(1,8,9)))
    assert not feasible(ts,(0,1,2,3),3,(1,1,(1,1,1,1)))
    print("policy survives a masked failure, distinct IDs split the required alias")
    from historycorpusnumber_first_control import number,faithful
    events=[(2,False),(0,True),(1,False),(3,False)]
    r=number(events,keys)
    assert r==(0,1,0,1) and faithful(events,keys,r)
    assert len(set(number([(i,False) for i in range(4)],keys)))==1
    assert keys[0]!=keys[1] and not matches([2])
    print("two labels with a demand, one without, independent recognition failure")
    from historycorpusqueries_criterion_control import separate
    rows=[answers(groups,*k) for k in keys]
    assert separate(events,rows,[0]) and not separate(events,rows,[1])
    assert number(events,[row[:1] for row in rows])==r
    assert not matches([2])
    print("one ranked ordinary query suffices for recoding, recognition still fails")
    ids=list(range(len(keys)))
    profiles=[tuple(x==y for y in ids[1:]) for x in ids]
    expanded=[(x,False) for x in ids]+[(0,True)]
    assert separate(expanded,profiles,[0,1,2])
    assert all(not separate(expanded,profiles,[k for k in range(3) if k!=j]) for j in range(3))
    print("three singleton coordinates necessary for the alternative identity profiles")
