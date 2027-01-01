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
import ast,resource
sys.path.append(str(base/'robust71'))
from joint import roster
assert json.loads(json.dumps(options))==load('robust71/offers.json')
names=roster({p:r for p,r in options.items() if r!=[(0,1,1)]})
policy=load("binary74/policy.json")
assert names==policy["names"]
kvec=list(map(max,zip(*policy["plans"])))
dest=Path(sys.argv[3])
rows=[]
charges=[]
for p,k in zip(names,kvec,strict=True):
    node=roots[p]
    fixedbits=(ref&files[p])&~sum(m for m in members.values() if m&files[p]==m)
    for cost,count in sorted(node.poly.items()):
        if not k: break
        for i in range(count):
            if not k: break
            x=read(node,cost,i)|fixedbits
            w['rank']+=1
            assert w['rank']<=1000
            if x in marks[p]: continue
            z=ref&~files[p]|x
            assert x not in free[p]|bad[p] and price(z)==low+cost and legal(z)
            raw=key(p,x)
            (dest/str(len(rows))).write_bytes(raw)
            rows.append(['021',p,x,hashlib.sha256(raw).hexdigest()])
            charges.append([cost,i,len(raw)])
            k-=1
    assert not k
assert len(rows)==len({(p,x) for _,p,x,h in rows})==len({(p,h) for _,p,x,h in rows})==88
for name,obj in [('keys',rows),('charges',charges)]: (dest/(name+'.json')).write_text(json.dumps(obj)+'\n')
print(w,len(rows),sum(c[2] for c in charges))
print('rss',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,file=sys.stderr)
from acquisition import Catalog,Planner
optional=[(p,x//(files[p]&-files[p])) for n,p,x,h in rows]
offers={p:sorted([x//(m&-m) for x in free[p]]+[x for name,x in optional if name==p]) for p,m in files.items()}
schedules=[[k for i,p in enumerate(names) for k in [z for z in optional if z[0]==p][:plan[i]]] for plan in policy['plans']]
cat=Catalog(a,b,t,offers)
planner=Planner(cat,optional)
out={k:spec[k] for k in ['old','new','target']}
out.update(offers=offers,identity=planner.identity,schedules=schedules,volume=V,ceiling=D)
(dest/'dispatch021.json').write_text(json.dumps(out,sort_keys=True,indent=1)+'\n')
print('identity',planner.identity,len(cat.boxes))
