import sys,subprocess,hashlib
from pathlib import Path
from collections import defaultdict
root=Path(sys.argv[1])
raw=subprocess.check_output([root/'probe','columns'])
head,*lines=raw.splitlines()
n,m,cap=map(int,head.split())
print('columns',n,m,cap,hashlib.sha256(raw).hexdigest())
assert m==len(lines)==95 and n==1425 and cap==1
groups=defaultdict(list)
cols={}
for i,line in enumerate(lines):
    j,meta,*col=map(int,line.split())
    assert i==j and len(col)==n
    cols[j]=col
    groups[meta,tuple(col)].append(j)
print([g for g in groups.values() if len(g)>1])
print('diff',[(i,sum(x!=y for x,y in zip(cols[i],cols[86]))) for i in (1,85,86,87,88,89,90)])

from collections import Counter
eff=subprocess.check_output([root/'probe','effects'])
print('action digest',hashlib.sha256(eff).hexdigest())
action=defaultdict(list)
for line in eff.splitlines():
    j,i,b,k,*A=line.split()
    assert len(A)==int(k) and int(i)==len(action[int(j)])
    action[int(j)].append((int(b),tuple(A)))
assert all(len(action[j])==n for j in range(m))
for t in [87,88,89,90]:
    print(t,Counter((u==v,i,j) for (i,u),(j,v) in zip(action[86],action[t])))
meta={int(r.split()[0]):r.split()[1] for r in lines}
rel=defaultdict(list)
for j in range(m):
    rel[meta[j],tuple(v for _,v in action[j])].append(j)
print('shape',[g for g in rel.values() if len(g)>1])

base={i:min(g) for g in groups.values() for i in g}
bulk=base|{j:86 for j in range(86,90)}
assert all([a for _,a in action[j]]==[a for _,a in action[86]] and meta[j]==meta[86] for j in range(86,90))
def same(q,v,z,fold):
    return z==v or (fold and q<165 and canon[z]==canon[v])
import itertools,sys,subprocess,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import cache
root=Path(sys.argv[1])
table=(root/'table').read_bytes()
assert hashlib.sha256(table).hexdigest()=='0d2b1b95fee23e2bfd412923123c5fbe1cd863ccfb962fd0b73c498dd671f076'
rows=[[tuple(map(int,x.split(b','))) for x in r.split(b';')[:-1]] for r in table.splitlines()]
work=Counter()
def step(q,c):
    assert work['all']<5000000
    work['all']+=1
    work[phase]+=1
    return rows[c][q+(165 if q>=165 else 0)+((129 if q>=165 else 165) if c==0 else 0)]
def walk(s,q,i,log):
    token=i
    mark=-1
    sym=0
    kw=q>=165
    while True:
        ch=s[i] if i<len(s) else 0
        u=step(q,ch)
        log.append((i,q,u))
        nxt,skip,setmark,val,yes=u
        assert setmark==yes and (val!=65535)==yes
        if yes:mark=i;sym=val
        if nxt<0:break
        if ch:
            i+=1
            if skip:token=i
        q=nxt+165*kw
    return token,mark,i,sym,int(mark!=-1),ch if not kw and mark<0 else -1
def compile_guard(scans,blocks,cost,fold):
    birth=defaultdict(list)
    for j,(q,i,t,m,p,z,y,e) in enumerate(scans):
        assert y==(m!=-1)
        birth[i].append((j,q,i==t,m==-1 and z==0))
    def move(active,i,ch):
        cost['positions']+=1
        out=[]
        active=active+tuple(birth.get(i,()))
        cost['span']=max(cost['span'],len(active))
        for j,q,T,M in active:
            _,_,t,m,p,z,_,e=scans[j]
            while True:
                nxt,skip,setmark,val,yes=step(q,ch)
                if setmark:M=i==m and same(q,val,z,fold)
                if nxt<0:
                    if i!=p or not T or not M or (e>=0 and ch!=e):return None
                    break
                q=nxt+165*(q>=165)
                if ch:
                    if i>=p:return None
                    if skip:T=i+1==t
                    out.append((j,q,T,M))
                    break
        return tuple(out)
    nodes=[None,None]
    known={}
    @cache
    def go(b,active):
        cost['states']+=1
        if b==len(blocks):return int(not active)
        i,menu=blocks[b]
        kids=[]
        for word in menu:
            a=active
            for x,ch in enumerate(word,i):
                a=move(a,x,ch)
                if a is None:break
            kids.append(0 if a is None else go(b+1,a))
        if len(set(kids))==1:return kids[0]
        key=b,tuple(kids)
        if key not in known:known[key]=len(nodes);nodes.append(key)
        return known[key]
    root=go(0,())
    cost['nodes']+=len(nodes)-2
    go.cache_clear()
    def check(indices):
        k=root
        while k>1:
            cost['query']+=1
            b,kids=nodes[k]
            k=kids[indices[b]]
        return k
    return check


assert all([(v!=0) for v in cols[j]]==[v!=0 for v in cols[86]] for j in range(86,90))
import itertools,json,gzip
with gzip.open(Path(__file__).parent.parent/'saved192/payload2.json.gz') as f:data=json.load(f)
assert set(data['entries'][48:56])=={'package p\n'+''.join(f'var A{i} = {x}\n' for i,x in enumerate(w)) for w in itertools.product(['123','10i'],repeat=3)}
print('saved verified')
def probe(s):
    raw,v,obs,label=subprocess.check_output([root/'probe'],input=f'{len(s)} 1\n'.encode()+s).decode().rstrip('\n').split('\t')
    calls=[tuple(map(int,x.split(','))) for x in raw.split()]
    return calls,int(v),obs,label
for exp in [b'a[%s](x)',b'a[x](%s)',b'a[%s]',b'a[%s](123)',b'a[%s]{}',b'a[%s, x](x)',b'f[%s]()',b'a[%s]+x']:
    def sample(token):return b'package p\nvar y = '+exp%token+b'\n'
    r=[probe(sample(t)) for t in (b'123',b'10i')]
    print(exp,*[(len(x),v,o,l) for x,v,o,l in r])
    if len(r[0][0])!=len(r[1][0]):
        for x,_,_,_ in r:print([a for a in x if a[5] in (86,88)])

