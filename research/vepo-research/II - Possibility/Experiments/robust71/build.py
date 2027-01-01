from branch import *
from charge import allocate
from pathlib import Path
from line_edits import compile_family,_lines
from synthesis import _group
import json,sys,hashlib
from source import fetch,direct
base=Path(__file__).resolve().parent.parent
spec=json.loads(Path(sys.argv[2]).read_bytes())
idx0=json.loads((base/'obligations11/sources.json').read_bytes())
a,b,t=[fetch(idx0,sys.argv[1],spec[k]) for k in ['old','new','target']]
check=direct(a,b)
f=compile_family(a,b)
paths=_group(f,t)
owner={x:p for p,q in paths.items() for x,_ in q if x}
files={p:sum(x for x in owner if owner[x]==p) for p in sorted(set(owner.values()))}
off={(p,x) for p,x in spec['optional']}
free={p:{x*((m&-m)) for x in spec['offers'][p] if (p,x) not in off} for p,m in files.items()}
ref0=int(next(x for x in (base/'native50/result.txt').read_text().splitlines() if x.startswith('winner 021 ')).split()[2],16)
def load(name): return json.loads((base/name).read_bytes())
flags={}
for folder in ['native50','relative51']:
    for (n,p,x,h),y in zip(load(folder+'/keys.json'),load(folder+'/labels.json'),strict=True):
        if n=='021': assert flags.setdefault((p,x),y)==y
fixed={p for p,m in files.items() if flags[p,ref0&m]}
assert len(fixed)==17 and sum(map(len,free.values()))==296
assert all((ref0&m) in free[p] for p,m in files.items())
bad={p:{x for (s,x),y in flags.items() if p==s and y and p not in fixed} for p in files}
assert all(free[p].isdisjoint(bad[p]) for p in files)
print('base',len(flags),len(fixed),sum(map(len,bad.values())),flush=True)
members,rules,terms,seq=prepare(f,t)
freeze=sum(files[p] for p in fixed)
pins=[(x.bit_length()*(1 if ref0&x else -1),) for x,m in members.items() if m&freeze]
frames=(members,rules+pins,terms,seq)
w=Counter()
Q,D,V=74,12263,10**12
result=[0]*(Q+1)
winner=None
def key(p,x):
    return b''.join(row for bit,words in paths[p] for row in words[bool(bit&x)])
for roots,ref,low,rr in leaves(frames,f.clauses,owner,D,w):
    options={}
    marks={}
    def legal(mask): return all(any(bool(mask&idx(abs(v)))==(v>0) for v in c) for c in rr)
    def price(mask): return sum(c for b,c in terms.items() if mask&b==b)
    assert price(ref)==low and legal(ref)
    for p,r in roots.items():
        marks[p]={}
        for x in free[p]|bad[p]:
            z=ref&~files[p]|x
            if not all(z&m in [0,m] for m in members.values()) or not legal(z): continue
            c=price(z)-low
            if c<=D-low:
                assert c in r.poly
                marks[p][x]=c
        options[p]=[]
        total=0
        for c,n in sorted(r.poly.items()):
            if c>D-low: continue
            total+=n
            known=sum(d<=c and x in free[p] for x,d in marks[p].items())
            neg=sum(d<=c and x in bad[p] for x,d in marks[p].items())
            assert known+neg<=total
            if total>neg: options[p].append((c,known,total-neg))
    print('leaf',low,len(rr),sum(row[-1][2] for row in options.values() if row),flush=True)
    assert low==12243 and w['leaves']==1
    Path(sys.argv[3]).write_text(json.dumps(options,sort_keys=True)+'\n')
    for p,row in options.items():
        if row!=[(0,1,1)]:print(p,row[:4],row[-1])
