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
from twophase import optimize
from eight import compile_parallel
from mixed import minimum
from itertools import combinations_with_replacement
c=Counter()
for z in targets():
    a=optimize(z)
    if a is None:
        assert not possible(z)
        continue
    w=len(minimum(z,K).atoms)
    assert a.work<=2*w,(z,w,a)
    c['best']+=w;c['new']+=a.work;c['old']+=compile_parallel(z).work;c['plans']+=1
    c['tied2']+=int(a.work==2*w)
print(c,flush=True)
for r in (2,3,4):
    roots=tuple(bytes([97+i]) for i in range(r))
    edges=list(product(roots,repeat=2))
    for arcs in combinations_with_replacement(edges,3):
        names=[str(i).encode() for i in range(3)]
        src=[p+b'/s'+n for (p,q),n in zip(arcs,names)]
        dst=[q+b'/t'+n for (p,q),n in zip(arcs,names)]
        z=Plan(roots,tuple(sorted((p,P) for p in src)),tuple(sorted((q,Original(p)) for p,q in zip(src,dst))))
        w=optimize(z)
        opts=[sum(1+((mask>>roots.index(p))&1)+(1-((mask>>roots.index(q))&1)) for p,q in arcs)
              for mask in range(1,(1<<r)-1)]
        assert w.work==2*r+min(opts)
        c['splits']+=1
print(c,flush=True)
# Independently relax to just times for an ordinary (not itself
# selected) parked value. Both moves must avoid the parking barrier.
for depth in (7,8):
    T=range(depth-5,depth-1)
    for r in range(2,7):
        for stamps in product(T,repeat=r):
            total=0
            for x,y in zip(stamps,stamps[1:]+stamps[:1]):
                if y+2<x:
                    total+=1
                elif any(y+2<=t<u or u+1<t<x for t in range(1,depth+1) for u in set(stamps)):
                    total+=2
                else:
                    total+=3
            assert total>=2*r
            c['clock']+=1
print(c)
