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
canon={j:(86 if 86<=j<=89 else j) for j in range(95)}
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


def oracle(samples):
    result=[]
    for i in range(0,len(samples),225):
        a=samples[i:i+225]
        stream=b''.join(str(len(s)).encode()+b'\n'+s for s in a)
        result+=subprocess.check_output([root.parent/'serial54'],input=stream).decode().splitlines()
    return [r.split('\t')[-1] for r in result]

import random
rng=random.Random(197)
def stress():
    samples=[]
    for i in range(1100):
        front=rng.choice([b'package p\nvar y = ',b'package p\nfunc f(){',b'package p\ntype Q ',b''])
        noise=[b'a[',b'[',b'(',b'{',b'*/',b'F[',b'@',b'if ',b'1.2',b'\n',b' ',b'.',b':',b'x[']
        left=b''.join(rng.choices(noise,k=rng.randrange(0,5)))
        tail=rng.choice([b'](x)',b']{}',b'+x',b'].',b' @]',b'] //',b']()]'])
        expr=rng.choice([b'10i',b'123',b"'a'",b'.76',b'0xFF',b'08',b'0x1p-2',b'1e9i',b'0b101',b'1.23',b'0_8'])
        sep=rng.choice([b'',b'',b'\n',b'   ',b' '*260])
        samples.append(front+left+b'x['+sep+expr+tail+b' '.join(rng.choices(noise,k=rng.randrange(5)))+b'\n')
    def feed(seq,force=False):
        packet=b''.join(f'{len(s)} {k}\n'.encode()+s for s,k in seq)
        out=subprocess.check_output([root/'probe']+(['force'] if force else []),input=packet)
        parsed=[]
        for line in out.decode().splitlines():
            raw,steps,obs,label=line.split('\t')
            a=tuple(tuple(map(int,x.split(','))) for x in raw.split() if x[0].isdigit())
            events=tuple(x for x in raw.split() if not x[0].isdigit())
            parsed.append((a,events,int(steps),tuple(map(int,obs.split(','))),label))
        assert len(parsed)==len(seq)
        return parsed
    def safe(row):
        f=row[3]
        return f[0]<4096 and not f[6] and not f[7]

    ordinary=feed([(s,1) for s in samples])
    force=feed([(s,1) for s in samples],True)
    gold=oracle(samples)
    seen=Counter()
    for i,(a,b,g) in enumerate(zip(ordinary,force,gold,strict=True)):
        states=defaultdict(list)
        for e in b[1]:
            if e.startswith('P'):
                st,p=map(int,e[1:].split(','))
                states[p].append(st)
        triple=any(len(v)>=3 for v in states.values())
        tri=any(len(set(v))>=3 for v in states.values())
        seen.update(probes=b[3][8],hit=b[3][9],origin=b[3][10],refused=int(not safe(b)),stale=int(b[3][0]>=4096),changed=int(a[0]!=b[0]),diff=int(a[1]!=b[1]),label=int(b[-1]!=g),triple=int(triple),distinct=int(tri))
        if (triple and seen['triple']<3) or (tri and seen['distinct']<3) or a[1]!=b[1] or b[-1]!=g:print(i,samples[i],dict(states),a[3],b[3],a[-1],b[-1])
        assert a[-1]==g
        if safe(b):assert a[1]==b[1] and b[-1]==g
    print(seen)
stress()
