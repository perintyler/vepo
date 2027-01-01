from pathlib import Path
import sys,json
from orient import *
from synthesis import _group
from line_edits import compile_family,_lines
from source import fetch,direct
base=Path(__file__).resolve().parent.parent
lines=(base/'synthesis45/real.txt').read_text().splitlines()
for case,k in zip(lines[::2],lines[1::2]):
    name,*refs=case.split()
    print('input',case,flush=True)
    index=json.loads((base/('obligations11' if name=='021' else 'search14')/'sources.json').read_bytes())
    a,b,t=[fetch(index,sys.argv[1 if name=='021' else 2],ref) for ref in refs]
    f=compile_family(a,b)
    owner={x:p for p,q in _group(f,t).items() for x,_ in q if x}
    files={p:sum(x for x in owner if owner[x]==p) for p in set(owner.values())}
    frames=prepare(f,t)
    D=json.loads(k)['lower']+20
    w=Counter()
    prior=int(next(x for x in (base/'implicit68/large.txt').read_text().splitlines() if x.startswith('count '+name)).split()[4])
    try: answer=optimum(frames,f.clauses,owner,D,w)
    except OverflowError as exc:
        print('cap',name,str(exc),w,flush=True)
        continue
    v,low,e,caps,roots,fixed,added=answer
    print('result',name,v,prior,low,e,w,flush=True)
    assert v<=prior and v>=w['greedy']
    print('plan',added,[(p,k,sum(n for d,n in r.poly.items() if d<=k)) for (p,r),k in zip(roots.items(),caps) if k or r.poly[0]>1])
    check=direct(a,b)
    budget=Budget()
    for rank in [0,v//2,v-1]:
        u,delta=unpack(roots,fixed,caps,rank)
        tree=f.materialize(u)
        assert check(tree)
        value=sum(distance(_lines(tree.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(tree.keys()|t.keys()))
        assert value==low+delta<=D
        if rank==v-1: assert delta==e
        print('rank',rank,value,hex(u))
    print('points',budget,flush=True)
