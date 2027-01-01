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
from eight import compile_parallel
from test_eight import hard
# Relaxed states (before/occupied/after selected root visit, count in A).
# Unbounded redistribution between marked steps, including during gaps.
def lower(opt):
    states={(0,0,2)}
    edges=0
    for time in range(1,10):
        nxt=set()
        for x,y,i in states:
            for a,b,j in product(range(x,min(x+1,2)+1),range(y,min(y+1,2)+1),range(5)):
                if a!=x and max(i,j)>1 or b!=y and min(i,j)<3:continue
                if a==1 and j>1 or b==1 and j<3:continue
                if opt and time<3 and (a or b):continue
                nxt.add((a,b,j));edges+=1
        if (2,2,2) in nxt:return time,edges
        states=nxt
for opt in [False,True]:
    d,n=lower(opt)
    w=compile_parallel(hard(opt))
    print('lower',opt,d,n,w.work,flush=True)
    assert d==w.depth==7+opt
c=Counter()
for z in targets():
    result=compile_parallel(z)
    if not result:
        assert not possible(z)
        c['impossible']+=1
        continue
    c[result.depth]+=1
    w=[a for layer in result.layers for a in reversed(layer)]
    assert len(w)<=2*len(z.inputs)+len(z.outputs)+2*len(z.roots)
    for layer in result.layers:
        names=[tuple({p for p,_ in a.inputs+a.outputs}) for a in layer]
        assert not any(conflict(p,q) for x,y in permutations(names,2) for p in x for q in y)
    assert compile_edits(w)==z
    for flag in (0,1):
        t={p:v if isinstance(v,Leaf) else Leaf(1,p) for p,v in z.inputs if flag or v is P}
        t[b'other']=K
        assert direct(w,t)==apply(z,t)
print(c)
from eight import limit
from mixed import minimum
stats=Counter()
for z in targets():
    w=compile_parallel(z)
    if w is None:continue
    best=len(minimum(z,K).atoms)
    assert w.work<=3*best
    for p in (1,2,5):
        s=limit(w,p)
        assert s.depth<=7+(3*best+p-1)//p
        assert all(len(row)<=p for row in s.layers)
    stats['best']+=best
    stats['work']+=w.work
print(stats)
