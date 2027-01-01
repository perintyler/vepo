from functools import cache
from collections import Counter
from itertools import product
from pathlib import Path
import json
C=Counter()
def step(k,z=1):
    assert C.total()+z<=5000000
    C[k]+=z
    assert C['dp']+C['state']+C['settled']+C['queued']<400000
def size(o):return len(json.dumps(o,separators=(',',':'),ensure_ascii=False).encode())
def load(i):
    D=json.loads((Path(__file__).parent.parent/'transport174'/f'payload{i}.json').read_bytes())
    assert [t['active'] for t in D[:2]]==[4095,0]
    cost={}
    head={}
    for case,t in enumerate(D[:2]):
        for j,msg in zip('xybz',t['observed'],strict=True):
            V=[size(o)+size(o['delta_id'])+2 for o in msg['report']['results']]
            assert V[:6]==V[6:]
            cost[j,1-case]=tuple(V[:6])
            value=msg['wire']-sum(V)
            assert head.setdefault(j,value)==value>0
        assert cost['b',1-case]==cost['z',1-case] and head['b']==head['z']
    return cost,head
cost,head=load(1)
assert (cost,head)==load(2)
print(cost,head)
S={'x':3,'y':12,'b':15}
R=(5,5,6,9,10,10)
def idx(m):return [i for i in range(6) if m>>i&1]
def union(a):
    n=0
    for i in idx(a):n|=R[i]
    return n
price={}
for i,r in enumerate(R):
    for j in 'xy':
        assert price.setdefault(r&S[j],cost[j,1][i])==cost[j,1][i]
        assert 0<cost[j,1][i]<cost['b',1][i]<cost['x',1][i]+cost['y',1][i]
def end(n,m):
    return sum(price[x] for x in price if n&x&~m)
def oracle(a):
    b=sum(cost['b',1][i] if a>>i&1 else cost['b',0][i] for i in range(6))
    d={x:sum(bool(R[i]&x) for i in idx(a))-1 for x in price if union(a)&x}
    def save(i):
        step('drop')
        if i==6:return 0
        best=save(i+1)
        if a>>i&1:
            for j in 'xy':
                lose=R[i]&~S[j]
                if not d[lose]:continue
                d[lose]-=1
                best=max(best,cost['b',1][i]-cost[j,1][i]+save(i+1))
                d[lose]+=1
        return best
    target=b-save(0)
    exact=10**9
    for word in product(S,repeat=a.bit_count()):
        step('brute')
        m=v=0
        for i,j in zip(idx(a),word):
            m|=R[i]&S[j]
            v+=cost[j,1][i]
        if m==union(a):exact=min(exact,v)
    assert target==exact+(6-a.bit_count())*362
    return target
from forest import simulate,E,P,B
@cache
def solve(u,n,m,menu):
    step('dp')
    assert n==m
    if not u:return 0
    best=10**12
    for i in idx(u):
        dead=solve(u^(1<<i),n,n,menu)
        for j in menu:
            if R[i]&~(n|S[j]):continue
            step('option')
            live=solve(u^(1<<i),n|R[i],n|R[i],menu)
            val=dead+live+((cost[j,0][i]+cost[j,1][i])<<(u.bit_count()-1))
            best=min(best,val)
    return best
import heapq,sys
menu=sys.argv[1]
def subs(m):
    mask=m
    while True:
        yield m
        if not m:break
        m=(m-1)&mask
root=(63,0,0)
states={}
edges={j:[] for j in menu}
def visit(h):
    if h in states:return states[h]
    step('state')
    u,n,m=h
    label=states[h]=1<<len(states)
    v=solve(u,n,m,menu)
    N=1<<u.bit_count()
    for j in menu:
        for f in subs(u):
            for b in subs((n&~m&S[j]) if j!='b' else 0):
                if not f or union(f)&~(n|S[j]):continue
                step('act')
                z=N*end(b,0)+N*sum(cost[j,0][i]+cost[j,1][i] for i in idx(f))//2
                out=[]
                assert len(list(subs(f)))==1<<f.bit_count()
                for l in subs(f):
                    step('child')
                    s=(u^f,n|union(l),m|b|(union(l)&S[j]))
                    z+=solve(*s,menu)
                    if z>v:break
                    out.append(s)
                else:
                    assert z==v
                    need=0
                    for s in set(out):need|=visit(s)
                    edges[j].append((label,need,f,b))
    return label
goal=visit(root)
base=sum(z for (u,n,m),z in states.items() if not u and n==m)
print('start',menu,len(states),{j:len(e) for j,e in edges.items()},C,flush=True)
def prepend(j,z):
    seen=z
    for parent,k,_,_ in edges[j]:
        step('test')
        if not k&~z:seen|=parent
    return seen
def search():
    queue=[(0,'',base)]
    dist={base:0};settled=[]
    while queue:
        d,w,z=heapq.heappop(queue)
        if dist[z]!=d:continue
        if z&goal:return d,w
        for big in settled:
            step('dom')
            if not z&~big:break
        else:
            step('settled')
            settled.append(z)
            for j in menu:
                a=prepend(j,z)
                k=d+head[j]
                if k<dist.get(a,10**10):
                    step('queued')
                    dist[a]=k
                    heapq.heappush(queue,(k,j+w,a))
    assert False
d,w=search()
print('cover',d,w,C,flush=True)
mask=[base]
for j in reversed(w):mask.insert(0,prepend(j,mask[0]))
table={}
def replay(a):
    u,n,m=root
    paid=0;times=set()
    for t,j in enumerate(w):
        step('replay')
        h=states[u,n,m]
        assert h&mask[t]
        if h&mask[t+1]:continue
        f,b=next((f,b) for x,k,f,b in edges[j] if x==h and not k&~mask[t+1])
        table[f'{t},{u},{n},{m}']=f,b
        times.add(t)
        paid+=sum(cost[j,(a>>i)&1][i] for i in idx(f))+end(b,0)
        u^=f
        n|=union(a&f)
        m|=b|(union(a&f)&S[j])
    assert not u and n==m
    assert paid==simulate(E,P,B,a)[0]
    return paid,times
runs=[replay(i) for i in range(64)]
v=sum(p for p,s in runs)
assert v==solve(*root,menu)
used=[sum(t in s for p,s in runs) for t in range(len(w))]
assert min(used)>0
wire=128*v+sum(head[w[t]]*(4096-(64-k)**2) for t,k in enumerate(used))
print('verified',v,used,wire,len(table),C)
Path(__file__).with_name('controller.json').write_text(json.dumps(dict(word=w,table=table),sort_keys=True,separators=(',',':'))+'\n')
import gzip
for trial in (1,2):
    with gzip.open(Path(__file__).parent.parent/'large177'/f'payload{trial}.json.gz') as f:
        data=json.load(f)
    stats=Counter()
    for tr in data[:64]:
        slots=set()
        for g in range(16):
            a=(tr['active']>>(6*g))&63
            slots|=runs[a][1]
            stats['rows']+=runs[a][0]
        stats['head']+=sum(head[w[i]] for i in slots)
        stats['calls']+=len(slots)
    print('composed',trial,stats,stats['rows']+stats['head'])

