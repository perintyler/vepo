from guards import *
from itertools import product,permutations
from realize import possible,realize
from collections import Counter
K=Leaf(7,b'x')
P=Guard.PRESENT
def conflict(p,q):
    return p==q or p.startswith(q+b'/') or q.startswith(p+b'/')
def direct(word,tree):
    tree=tree.copy()
    for atom in word:
        if atom.inputs:
            (p,t),=atom.inputs
            if t is P and p not in tree or isinstance(t,Leaf) and tree.get(p)!=t:return
            old=tree.pop(p,None)
        if atom.outputs:
            (q,v),=atom.outputs
            if any(conflict(q,x) for x in tree):return
            tree[q]=v if isinstance(v,Leaf) else old
    return tree
def rows(paths,values):
    for vs in product([None,*values],repeat=len(paths)):
        a=tuple((p,v) for p,v in zip(paths,vs) if v)
        if any(conflict(p,q) for (p,_),(q,_) in permutations(a,2)):continue
        os=[v for _,v in a if isinstance(v,Original)]
        if len(os)==len(set(os)):yield a
def targets():
    for rs,paths in [((b'a',),[b'a',b'a/0',b'a/1',b'a/2']),
                     ((b'g/a',b'g/b'),[b'g/a',b'g/a/0',b'g/a/1',b'g/b',b'g/b/0'])]:
        for ins in rows(paths,[P,Guard.ANY,K]):
            for outs in rows(paths,[K]+[Original(p) for p,t in ins if t is P]):
                yield Plan(rs,ins,outs)
c=Counter()
for z in targets():
    w=realize(z)
    assert (w is not None)==possible(z)
    c[len(z.roots),possible(z)]+=1
    if w is None:continue
    assert len(w)<=2*len(z.inputs)+len(z.outputs)+2*len(z.roots)
    for any_flag in (0,1):
        t={p:v if isinstance(v,Leaf) else Leaf(1,p) for p,v in z.inputs if any_flag or v is P}
        t[b'other']=K
        assert direct(w,t)==apply(z,t)
        for r in z.roots:
            if r not in t:
                assert direct(w,t|{r+b'/9':K}) is None
print(c,flush=True)
paths=[b'a',b'a/x',b'a/y',b'b']
atoms=[put(p,K,t) for p in paths for t in [*Guard,K]]+[delete(p,t) for p in paths for t in (P,K)]+[move(p,q) for p,q in permutations(paths,2)]
states={Plan()}
for i in range(3):
    states={u for s in states for a in atoms if (u:=compose(s,a)) is not None}
    assert all(possible(z) for z in states)
    print(i+1,len(states),flush=True)
