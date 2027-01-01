from pathlib import Path
import sys,json
from calibrate import *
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
        members,rules,terms,_=prepare(f,t)
        low,data,decode,meta,w=observations(members,rules,terms,f.clauses)
    except (AssertionError,OverflowError) as e:
        print('stopped',type(e),e,flush=True)
        raise
    assert low==json.loads(k)['lower']
    print('messages',meta,w,'low',low,'files',len(files))
    first,j=onset(f.clauses,owner,low,data)
    print('radius',first,'hunk',onset(f.clauses,{x:x for x in owner},low,data)[0])
    for r in (0,1,4,20,32,10**8):
        print('blocks',r,partition(f.clauses,owner,low,data,r),flush=True)
    if first==INF: continue
    check=direct(a,b)
    budget=Budget()
    c=f.clauses[j]
    mix=0
    print('breaking',j,c)
    for h,(p,m) in enumerate(split_clause(c,owner).items()):
        cost=data[j][m]
        u=decode(cost)
        source=f.materialize(u)
        assert check(source)
        value=sum(distance(_lines(source.get(q,b'')),_lines(t.get(q,b'')),budget) for q in sorted(source.keys()|t.keys()))
        assert value==cost[0]<=low+first
        mix=u if h==0 else (mix&~files[p])|(u&files[p])
        print('witness',p,value,hex(u))
    assert all(bool(mix&idx(abs(x)))==(x<0) for x in c)
    assert not check(f.materialize(mix))
    print('illegal',hex(mix),budget,flush=True)
