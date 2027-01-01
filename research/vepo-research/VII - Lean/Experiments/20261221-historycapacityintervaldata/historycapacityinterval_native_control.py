"""Check endpoint transfer on ranked keys."""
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
    groups=[{0,1},{0,2}]
    tags=(None,"failed")
    keys=[]
    for i,g in enumerate(graphs):
        passed={x for x,(w,v) in enumerate(zip(words,refs,strict=True))
                if all(raw(g,w,q) for q in steps[v])}
        k=code(groups,tags,passed)
        assert answers(groups,*k)==answers(groups,tags,passed)
        keys.append(k)
    assert keys[0]!=keys[1]==keys[2]==keys[3]
    log=[keys[0],None,keys[1],keys[2],None,keys[3]]
    assert [None if k is None else k==keys[0] for k in log]==[True,None,False,False,None,False]
    from historyresidence_budget_control import ok,shortest
    from historyresidence_force_control import traces
    f=tuple(keys.index(k) for k in keys)
    src=(4,4,(1,1,1,1))
    dst=(2,3,(2,1))
    assert shortest(src,dst,f) is None and shortest(src,(1,3,(2,1)),f)==4
    t,=traces(where,[[0,1,2,3]])
    assert ok(src,t) and ok(dst,[(f[x],b) for x,b in t])
    from historycausal_policy_control import game
    small=(1,1,(1,1,1,1))
    assert game(small,dst,f,5)[0]
    one=(1,3,(2,1))
    assert game(small,one,f,2)[0] and not game(small,one,f,3)[0]
    assert shortest(small,one,f) is None
    from historypreview_compare_control import language,game,criterion
    ts=language(small,f,5)
    table=[game(ts,d,one) for d in range(6)]
    assert table==[criterion(small,one,f,5,d) for d in range(6)]
    assert table==[False]*3+[True]*3
    from historybelief_union_control import unions
    clean=language(small,f,5,False)
    assert max(map(len,unions(ts,1).values()))==2
    assert max(map(len,unions(clean,1).values()))==1
    assert game(clean,1,one) and not game(ts,1,one)
    from historycapacity_systems_control import profile,transfers
    from historyobligations_language_control import graph
    from historycapacitypositive_law_control import restricted
    from historycapacityinterval_range_control import criterion,product,box
    from historyresidence_budget_control import fits
    count=0
    family={t for t in ts if len(t)<=3}
    ps=[profile(graph(family,d)) for d in range(4)]
    for i,j,m in product(range(4),range(4),range(4)):
        lo,hi=(1,0),(2,3)
        caps=product(range(3),range(m,6),box(lo,hi))
        assert criterion(ps[i],ps[j],m,lo,hi)==all(
            not all(fits(c,x) for x in ps[i]) or all(fits(c,x) for x in ps[j]) for c in caps)
        count+=1
    print(count,"ranked interval comparisons")
