"""Exercise a projected chain and a score-changing synthetic shortcut."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historybranchadaptive-native-") as folder:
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
    from range_order_control import answer,distances
    from historyfrontier_verify_control import raw
    chain=[(c,a),(a,base)]
    assert set(chain)<=set(hi) and (c,base) not in hi
    alt=chain+[(c,base)]
    assert set(distances(chain,c))==set(distances(alt,c))
    assert answer(chain,[c,base])==(2,base)
    assert answer(alt,[c,base])==(1,base)
    assert not raw(chain,[c,base],[1,base,1]) and raw(alt,[c,base],[1,base,1])
    print("acquired chain and synthetic edge change root cost and continued winner")
    # Preserve the ID order, project the two other vertices onto a new hub and root.
    hub,sink=sorted([b,z])
    leaves=[base,a,c]
    f=5
    fixed=[(hub,sink)]+[(i,hub) for i in leaves]+[(f,leaves[0]),(f,sink)]
    print("projected edges also in acquired DAG",sorted(set(fixed)&set(hi)))
    from itertools import product
    for flags in product([False,True],repeat=3):
        g=fixed+[(i,sink) for i,v in zip(leaves,flags,strict=True) if v]
        assert tuple(answer(g,[i,hub,f,f])[1]==sink for i in leaves)==flags
        assert all(answer(g,[i,hub,f])==(3,hub) for i in leaves)
    print("eight projected histories, one shared synthetic append")
    from historyboth_entry_control import view
    base_edges=fixed[:-2]
    varied=base_edges+[(leaves[0],sink)]
    w=[leaves[0],hub,f,f]
    for link in [[],[(f,sink)],[(f,leaves[0])],[(f,hub)]]:
        assert view(base_edges+link,w)==view(varied+link,w)
    before,after=(view(g+fixed[-2:],w) for g in [base_edges,varied])
    assert before==([f],hub,None) and after==([f],sink,None)
    print("projected binary witness differs only in the raw output")
    from historybranchbias_lists_control import choices
    order=[hub,sink,*leaves]
    for ps in choices(len(leaves)):
        extra=[(f,order[j]) for j in ps]
        rows=[view(g+extra,w) for g in (base_edges,varied)]
        assert (rows[0]!=rows[1])==(1 in ps and 0 not in ps and len(ps)>1)
    print("32 projected parent sets on five acquired ranks")
    for ps in choices(len(leaves)):
        extra=[(f,order[j]) for j in ps]
        sigs=set()
        for flags in product([False,True],repeat=3):
            g=base_edges+extra+[(i,sink) for i,v in zip(leaves,flags,strict=True) if v]
            sigs.add(tuple(view(g,[i,f])[2] for i in leaves))
        want=2**(4-len(ps)) if 1 in ps and 0 not in ps and len(ps)>1 else 1
        assert len(sigs)==want
    print("projected reduced profile counts across all parent masks")
    results=set()
    for flags in product([False,True],repeat=3):
        g=base_edges+[(i,sink) for i,v in zip(leaves,flags,strict=True) if v]
        observations=[]
        for parent in leaves[:2]:
            h=g+[(f,parent),(f,sink)]
            observations.append(tuple(view(h,[i,f])[2] for i in leaves))
        results.add(tuple(observations))
    assert len(results)==8
    print("two separate projected trials recover all eight histories")
    from historybranchpool_flip_control import signature
    for s in range(8):
        h=base_edges+[(i,sink) for j,i in enumerate(leaves) if s>>j&1]
        h+=[(f,hub),(f+1,f),(f+1,sink)]
        row=[view(h,[i,f+1])[2] for i in leaves]
        masks=range(8)
        assert tuple(all(r!=sink for j,r in enumerate(row) if g>>j&1)
                     for g in masks)==signature(s,masks)
    print("64 grouped verdicts from projected reduced winners")
    from historybranchsupport_support_control import failures,sparse
    def readings(s,gs):
        h=base_edges+[(i,sink) for j,i in enumerate(leaves) if s>>j&1]
        h+=[(f,hub),(f+1,f),(f+1,sink)]
        bits=[view(h,[i,f+1])[2]==sink for i in leaves]
        return tuple(not any(v and m>>j&1 for j,v in enumerate(bits)) for m in gs)
    d={0,7}
    a={0,3,5,6,7}
    assert not failures(3,d,a)
    a.remove(6)
    assert (7,0) in failures(3,d,a)
    gs=sparse(3,7,0)
    assert readings(7,gs)==readings(6,gs)
    assert all(readings(s,gs)!=readings(t,gs) for s in d for t in a if s!=t)
    print("one removed ranked acquisition creates a faithful incomplete menu")
    for s in range(8):
        h=base_edges+[(i,sink) for j,i in enumerate(leaves) if not s>>j&1]
        h+=[(f,hub),(f+1,f),(f+1,sink)]
        for m in range(1,8):
            word=[i for j,i in enumerate(leaves) if m>>j&1]+[f+1]
            top,raw,red=view(h,word)
            assert top==word and raw==red
            assert (red==sink)==(s&m==0)
    print("56 nonempty projected words using complementary shortcuts")
    from historybranchclass_express_control import partition
    graphs=[base_edges+[(i,sink) for j,i in enumerate(leaves) if not s>>j&1]
            +[(f,hub),(f+1,f),(f+1,sink)] for s in range(8)]
    changed=0
    for w in product(range(7),repeat=4):
        m=sum(1<<j for j,i in enumerate(leaves) if i in w) if f+1 in w else 0
        bits=partition(not m&s for s in range(8))
        rows=[view(h,w) for h in graphs]
        assert partition(z[2] for z in rows)==bits
        changed+=int(partition(z[1] for z in rows)!=bits)
    assert changed
    print("2401 projected partitions,",changed,"raw differences")
    from historybranchadaptive_tree_control import menus
    for n,s,gs in menus(where,3):
        if n!=3:
            continue
        lengths=[]
        for t,h in enumerate(graphs):
            trace=[]
            for g in gs:
                w=[i for j,i in enumerate(leaves) if g>>j&1]+[f+1]
                trace.append(g)
                if (view(h,w)[2]==sink)!=(not g&s):
                    assert t!=s
                    break
            else:
                assert t==s
            assert t!=s or trace==gs
            lengths.append(len(trace))
        assert max(lengths)==lengths[s]==s.bit_count()+(s!=7)
    print("64 projected query paths")
