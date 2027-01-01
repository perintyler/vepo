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
    ans=allocate(options,D-low,Q,w)
    for q,(size,ne,plan) in enumerate(ans):
        result[q]=max(result[q],size)
        if size>=V and (winner is None or (q,-size)<winner[0]):
            winner=(q,-size),roots,ref,low,marks,plan
print('work',w,'curve',result,flush=True)
(q,neg),roots,ref,low,marks,plan=winner
chosen={p:[ref&m] for p,m in files.items()}
probes=[]
for p,c,n,r in plan:
    chosen[p]=[x for x,d in marks[p].items() if d<=c and x in free[p]]
    assert len(chosen[p])==n
    node=roots[p]
    remaining=r
    fixedbits=(ref&files[p])&~sum(m for m in members.values() if m&files[p]==m)
    for cost,count in sorted(node.poly.items()):
        if not remaining or cost>c: break
        for i in range(count):
            if not remaining: break
            x=read(node,cost,i)|fixedbits
            w['rank']+=1
            assert w['rank']<=3000
            if x in marks[p]: continue
            assert x not in free[p]|bad[p]
            chosen[p].append(x)
            probes.append(['021',p,x,hashlib.sha256(key(p,x)).hexdigest()])
            remaining-=1
    assert remaining==0
assert sum(x not in free[p] for p,xs in chosen.items() for x in xs)==len(probes)==q
assert all(len(set(xs))==len(xs) and not set(xs)&bad[p] for p,xs in chosen.items())
assert all(chosen[p]==[ref0&files[p]] for p in fixed)
assert math.prod(map(len,chosen.values()))==-neg
for c in f.clauses:
    assert any(all(any(owner[idx(abs(v))]==p and bool(idx(abs(v))&x)==(v>0) for v in c) for x in chosen[p]) for p in {owner[idx(abs(v))] for v in c})
budget=Budget()
costs={p:[distance(_lines(key(p,x)),_lines(t.get(p,b'')),budget) for x in chosen.get(p,[0])] for p in paths}
worst=sum(max(cs) for cs in costs.values())
assert worst<=D
u=sum(chosen[p][costs[p].index(max(costs[p]))] for p in chosen)
assert check(f.materialize(u))
print('solution',q,-neg,low,worst,w['rank'],budget)
print('changes',[(p,c,n,r) for p,c,n,r in plan if n+r>1])
print('new',sum((p,x//(files[p]&-files[p])) not in off for _,p,x,h in probes))
dest=Path(sys.argv[3])
for name,value in [('keys',probes),('selected',chosen)]:
    (dest/(name+'.json')).write_text(json.dumps(value,sort_keys=True)+'\n')
