from pathlib import Path
from itertools import product
import sys
if '--saved' in sys.argv:sys.path.insert(0,str(Path.cwd()/'research/possibility'))
from repair_sources import *
from repair_rules import toggle
from source_space import shapes,seam_guards
from attached_rules import TRUE
from formula636 import formulas
from repair638 import guards
from nearest639 import family,visit,search
from test639 import actual
from ast import literal_eval

def native():
    with reader() as binary:
        w=Work()
        chunks=[("a",0,TRUE,-1),("a",1,TRUE,2),("a",2,TRUE,TRUE),("b",0,TRUE,1),("b",1,TRUE,TRUE)]
        blobs=[b'fn start() {}\n',b'//! file doc\n',b'fn middle() {}\n',b'fn extra() {}\n',b'fn last() {}\n']
        codes=shapes(binary,blobs,w)
        assert codes==[2,1,2,2,2]
        G=seam_guards(chunks,blobs,codes,w)
        assert G==[(-2,1)]
        repair=Repairs({1,2},[],G,{0:(TRUE,TRUE)})
        def image(x):
            z=x|{TRUE:True}
            return {p:b''.join(buf for (q,t,r,g),buf in zip(chunks,blobs) if p==q and z[abs(g)]==(g>0)) for p in 'ab'}
        x={1:False,2:True}
        old=image(x)
        scores=[]
        for a,b in product([True,False],repeat=2):
            y={1:a,2:b}
            files=image(y)
            good=min(shapes(binary,list(files.values()),w))>=0
            assert good==valid(y,G)
            if good:scores.append((sum(y[i]!=x[i] for i in x),len(changed(old,files))))
        assert sorted(scores)==[(1,1),(1,2),(2,2)]
        assert repair.nearest(x)==[frozenset({1}),frozenset({2})]
        print("native",codes,G,scores,dict(w))

def matching():
    path=Path(__file__).parent.parent
    expected={}
    for line in (path/'augment644/main.log').read_text().splitlines():
        if line.startswith('out '):
            pair,tail=line[4:].split(') ',1)
            expected[literal_eval(pair+')')]=literal_eval(tail[tail.index('['):])
    lines=(path/'repair638/double.log').read_text().splitlines()
    laws=guards()
    for pair,V,C,E,D,M in formulas():
        G=laws[pair]
        if not G:continue
        for j,F in enumerate([C,C+E]):
            p=(*pair,j)
            r=Repairs(V,F,G,D)
            seq,f=search(F,D,G,Work())
            assert not f and seq==r.program
            dag,roots=family(V,F,G,D,seq,Work())
            assert roots==r.roots and dag.nodes==r.dag.nodes
            ix=next(k for k,l in enumerate(lines) if l.startswith('sharp %d %d %d True'%p))
            pins=set(literal_eval('['+lines[ix-1].split(' [')[-1]))
            for mask in M+[pins]:
                x={i:i in mask for i in V}
                opt=r.nearest(x)
                assert set(opt)==actual(dag,roots,x)
                for s in opt:r.check(x,s)
            if p in expected:
                event=excess_event(F,D,seq,Work())
                a=Additions(V,F,event,D)
                assert sorted(a.bundle)==expected[p]
                x,y=a.example()
                assert valid(x,F+event) and valid(y,F)
                z=r.fallback(x)
                assert len(r.nearest(x)[0])+1==sum(x[i]!=z[i] for i in V)
            print("matched",p,len(roots),len(dag.nodes),len(opt),len(expected.get(p,[])))
native()
matching()
