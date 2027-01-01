from pathlib import Path
import sys,json
from local import *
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
    try:
        members,rules,terms,seq=prepare(f,t)
        low,data,decode,meta,w=observations(members,rules,terms,f.clauses)
    except (AssertionError,OverflowError) as e:
        print('stopped',type(e),e,flush=True)
        raise
    assert low==json.loads(k)['lower']
    print('messages',meta,w,'low',low,'files',len(files))
    K=20
    frames=(members,rules,terms,seq)
    solver=Solver()
    root=solver.solve(*frames)
    anchor=read(root,low,0)
    w=Counter()
    roots,frozen,lab=build(frames,owner,f.clauses,low,data,anchor,K,w)
    coeff,front=solve(roots,K,w)
    assert dict(coeff)=={d-low:n for d,n in root.poly.items() if d-low<=K}
    print('work',solver.work,w,flush=True)
    e,(v,caps)=max(front.items(),key=lambda t:t[1][0])
    g=greedy(roots,K)
    assert g<=v<=sum(coeff.values())
    print('count',name,len(roots),sum(coeff.values()),v,e,g,max(sum(n for d,n in r.poly.items() if d<=K) for r in roots.values()),flush=True)
    print('allocation',[(p,k,sum(n for d,n in r.poly.items() if d<=k)) for (p,r),k in zip(roots.items(),caps) if k or r.poly[0]>1])
    check=direct(a,b)
    budget=Budget()
    for rank in [0,v//2,v-1]:
        u,delta=unpack(roots,frozen,caps,rank)
        tree=f.materialize(u)
        assert check(tree)
        value=sum(distance(_lines(tree.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(tree.keys()|t.keys()))
        assert value==low+delta<=low+K
        if rank==v-1: assert delta==e
        print('rank',rank,value,hex(u))
    print('points',budget,flush=True)
