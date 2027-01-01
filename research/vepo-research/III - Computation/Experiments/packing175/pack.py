from functools import cache
from collections import Counter
from itertools import product
from pathlib import Path
import json
C=Counter()
def step(k,z=1):
    assert C.total()+z<=5000000
    C[k]+=z
    assert C['dp']+C['scs']<400000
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
B=[oracle(a) for a in range(64)]
print('oracle',sum(B),C)
act={}
@cache
def solve(u,n,m,menu):
    step('dp')
    if not u:return end(n,m)
    best=10**12
    for i in idx(u):
        dead=solve(u^(1<<i),n,m,menu)
        for j in menu:
            step('option')
            live=solve(u^(1<<i),n|R[i],m|(R[i]&S[j]),menu)
            val=dead+live+((cost[j,0][i]+cost[j,1][i])<<(u.bit_count()-1))
            if val<best:
                best=val
                act[u,n,m,menu]=i,j
    return best
def simulate(a,menu,store):
    u,n,m=63,0,0
    v=0
    seq=''
    log=Counter()
    while u:
        step('replay')
        i,j=act[u,n,m,menu]
        store[f'{u},{n},{m}']=i,j
        seq+=j
        u^=1<<i
        v+=cost[j,(a>>i)&1][i]
        log[j]+=1
        if a>>i&1:
            n|=R[i];m|=R[i]&S[j]
    for j in 'xy':
        if n&S[j]&~m:
            seq+=j
            log['repeats']+=(n&S[j]&~m).bit_count()
    return v+end(n,m),seq,log
def sub(a,b):
    it=iter(b)
    return all(x in it for x in a)
def norm(words):
    words=set(words)-{''}
    return tuple(sorted(w for w in words if not any(w!=v and sub(w,v) for v in words)))
@cache
def scs(words):
    step('scs')
    if not words:return ''
    def test(j):
        tail=norm(w[1:] if w.startswith(j) else w for w in words)
        return j+scs(tail)
    return min((test(j) for j in sorted({w[0] for w in words})),key=lambda s:(sum(head[k] for k in s),s))
for menu in ('xy','xyb'):
    target=solve(63,0,0,menu)
    table={}
    allruns=[simulate(a,menu,table) for a in range(64)]
    vals=[v for v,w,c in allruns]
    assert sum(vals)==target and all(v>=b for v,b in zip(vals,B))
    words=[w for v,w,c in allruns]
    print('opt',menu,target,'excess',target-sum(B),'worst',max(v-b for v,b in zip(vals,B)),sum((c for v,w,c in allruns),Counter()),'table',len(table),len(set(words)),norm(words),C,flush=True)
    word=scs(norm(words))
    def slots(w):
        r=set()
        for i,j in enumerate(word):
            if w.startswith(j):r.add(i);w=w[1:]
        assert not w
        return r
    uses=list(map(slots,words))
    E=[sum(head[word[i]] for i in a|b) for a in uses for b in uses]
    print('cover',word,sum(head[j] for j in word),'pair',128*target,sum(E),128*target+sum(E),C)
    Path(__file__).with_name(menu+'.json').write_text(json.dumps(dict(table=table,word=word),separators=(',',':'),sort_keys=True)+'\n')

