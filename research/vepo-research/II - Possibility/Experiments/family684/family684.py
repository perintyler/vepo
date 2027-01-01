from common683 import *
from minimum676 import anchor
from repair_rules import scope
from policy_proof import Policy
from policy_cube import VisibleCube

def source():
    a,b=anchor()
    doc=json.loads(Path("research/possibility/lift_policy.json").read_bytes())
    ix=Policy(a.x,b,a.F,a.D,a.K,doc)
    cube=VisibleCube(ix,a.K)
    return Pair(a.x,b,a.F,a.D,a.K),cube
def canonical(a):
    n,first,G,facts,gap=analyze(a,Work())
    assert not gap
    old,_=simplify_units(sorted(a.B|signed(a.obs,a.input)),Work())
    common,_=simplify_units(sorted(G),Work())
    fixed=common-old
    return a.x|{abs(i):i>0 for i in fixed},[(c,m) for c,t,m,final in facts]

def visible(a,x,free,edits):
    assert whole(a.x,free,a.B)
    assert whole(x,free,a.B)
    assert all(truth(x,free,q)==truth(a.x,free,q) for q in a.obs.values())
    effects=defaultdict(set)
    for c,m in edits:
        y=toggle(x,m)
        assert whole(y,free,a.F)
        assert all(truth(y,free,q)==truth(x,free,q) for q in a.D.values())
        delta=set()
        for j,q in a.obs.items():
            old,new=truth(x,free,q),truth(y,free,q)
            if old!=new:
                assert not old and not new
                delta.add(j)
        assert c==(len({a.K[j][0] for j in delta}),sum(a.K[j][2] for j in delta),len(m))
        effects[c].add(frozenset(delta))
    return dict(effects)
def lower(a,free,mode):
    hit=lambda q:free.isdisjoint(scope(q))
    if mode=='weak':B,F=({r for r in g if hit(r)} for g in (a.B,a.F))
    else:B,F=a.B,a.F
    pinned=hit if mode!='all' else lambda q:not truth(a.x,free,q)
    ids=[j for j,q in a.obs.items() if pinned(q)]
    K=[a.K[j] for j in ids]
    D={i:q for i,q in a.D.items() if pinned(q)}
    relax=Pair(a.x,B,F,D,K)
    answers={c:{frozenset(ids[j] for j in out^relax.input) for out in maps} for c,maps in relax.images().items()}
    print("lower",mode,len(ids),len(D),len(B),len(F),sorted((c,len(v)) for c,v in answers.items()),dict(relax.w))
    return answers
if __name__=='__main__':
    a,cube=source()
    x,edits=canonical(a)
    free={i for i,_ in cube.readers}
    change={i for i in a.x if a.x[i]!=x[i]}
    print("anchor",len(free),sorted(change),sorted(free&change))
    for mode in ['weak','hard','all']:
        try:r=lower(a,free,mode)
        except OverflowError as e:print("limit",mode,repr(e))
    ans=visible(a,x,free,edits)
    print("upper",sorted(ans),ans==r)
