import sys,hashlib,math,json
from pathlib import Path
base=Path(__file__).resolve().parent.parent
sys.path.extend(str(base/k) for k in ('volume55','direct54','obligations11'))
from dp import *
from menus import volume
import oracle
from source import direct
D,V=12263,10**12
a,b,t=oracle.snapshots(sys.argv[1])
check=direct(a,b)
seen=oracle.audit()
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
free,pool=[oracle.menus(a,b,seen,e) for e in (False,True)]
for d in (free,pool):
    for p in t: d.setdefault(p,[b''])
assert all(set(free[p])<=set(ws) for p,ws in pool.items())
assert len(pool)==195 and sum(map(len,pool.values()))<=600 and max(map(len,pool.values()))<=16
assert sum(sum(map(len,ws)) for ws in pool.values())<=24*1024**2
paid={p:sum(1<<i for i,w in enumerate(ws) if w not in free[p]) for p,ws in pool.items()}
keys={(p,hashlib.sha256(w).hexdigest()) for p,ws in pool.items() for w in ws if w not in free[p]}
assert len(keys)==sum(v.bit_count() for v in paid.values())==166
assert keys<={(p,h) for (p,k),(h,flag,d) in seen.items() if not flag}
print('paid',len(keys),len(set(h for p,h in keys)),sum(bool(m) for m in paid.values()))
meter=Counter()
costs={p:[oracle.distances(oracle.rows(w),oracle.rows(t.get(p,b'')),meter) for w in ws] for p,ws in pool.items()}
dom,boxes=oracle.boxes(a,b,pool,meter)
print('source',meter,flush=True)
def solve(d,B,W=20,Q=64):
    work=Counter()
    try: result=optimize(d,B,costs,paid,work,W,Q)
    finally: print('work',work,flush=True)
    verify(result,paid,costs,B)
    return result
def volume_at(f,q):
    return max([0]+[v for c,k,v,d in f if k<=q and c<=D])
def show(name,f):
    q=min((k for c,k,v,d in f if c<=D and v>=V),default=None)
    print(name,len(f),q,volume_at(f,0),volume_at(f,83),flush=True)
    if q is not None: print('boundary',volume_at(f,q-1),volume_at(f,q))
    return q
front=solve(dom,boxes,Q=83)
assert front[0][0]==12243
q=show('optimal',front)
assert volume_at(front,0)==1024
print('by charge',[(i,volume_at(front,i)) for i in range(84) if volume_at(front,i)>volume_at(front,i-1)])
# independent recomputation of an uncharged volume optimum, then shrink within it
work=Counter()
all_choices=volume(dom,boxes,costs,work)
assert work['states']<=20000 and work['retained']<=200000 and work['pairs']<=4000000
assert work['profiles']<=200000 and work['visits']<=2000000
c,z,un=max(r for r in all_choices if r[0]<=D)
print('uncharged',work,c,z,charge(un,paid),flush=True)
assert z==1706597351424 and valid(un,boxes)
# all subsets of this product feasible, choose the largest lossless removal fraction first
trim=dict(un)
while True:
    options=[(m.bit_count(),p,m&paid[p]) for p,m in trim.items() if m&paid[p] and m.bit_count()>1]
    if not options: break
    k,p,m=max(options)
    if size(trim)//k*(k-1)<V: break
    trim[p]^=m&-m
print('trim',charge(trim,paid),size(trim),price(trim,costs))
assert q is None or charge(trim,paid)>=q
if q is not None:
    winner=max((v,-c,d) for c,k,v,d in front if k==q and c<=D)[2]
    for menu in [winner,trim]:
        worst={p:max((costs[p][x.bit_length()-1],x.bit_length()-1) for x in bits(m))[1] for p,m in menu.items()}
        tree={p:pool[p][k] for p,k in worst.items() if pool[p][k]}
        assert check(tree) and price(menu,costs)==sum(costs[p][j] for p,j in worst.items())<=D
        assert size(menu)>=V and valid(menu,boxes)
    print('witness',json.dumps(winner,sort_keys=True))
    print("free coverage",sum(not (m&~paid[p]) for p,m in winner.items()))
    print('paid sizes',sorted((m.bit_count(),(m&paid[p]).bit_count()) for p,m in winner.items() if m&paid[p] or m.bit_count()>1))
# relaxation at same absolute ceiling. First test if free alone suffices
lo=sum(min(cs) for cs in costs.values())
lofree=sum(min(cs[i] for i in range(len(cs)) if not paid[p]>>i&1) for p,cs in costs.items())
print('independent floors',lo,lofree,flush=True)
relaxed=solve(dom,(),D-lofree,0)
if show('independent free',relaxed) is None:
    relaxed=solve(dom,(),D-lo)
    lower=show('independent',relaxed)
    if q is not None: assert lower<=q
