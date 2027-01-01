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
canon={i:min(g) for g in groups.values() for i in g}
assert canon[0]==0 and canon[1]==1 and list(canon.values()).count(1)==1
assert list(canon.values()).count(0)==1
assert canon[86]==canon[87]==86
canon={i:86 if i==87 else i for i in range(95)}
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

phase='keyword'
assert all(step(q,c)[3] not in (86,87) for q in range(165,294) for c in range(128))
import random
r=random.Random(191)
C=[]
for j in range(700):
    items=[[r.choice([b'package p\nvar x = ',b'package p\nfunc f(){',b'package p\ntype T ',b''])]]
    k=r.randint(1,5)
    for i in range(k+1):
        t=r.choices([b'x',b'(',b')',b'[',b']',b'{',b'}',b'.',b',',b':',b';',b'=',b'+',b'*',b'if',b'func',b'@',b'=',b'"'],k=r.randrange(0,6))
        items.append([b' '.join(t)+r.choice([b' ',b'',b'\n'])])
        if i<k:items.append([b'1234',b'1.23'])
    items.append([b'\n'])
    C.append(items)
samples=[b''.join(m[z%len(m)] for m in items) for items in C for z in range(2)]
stream=b''.join(f'{len(s)} 1\n'.encode()+s for s in samples)
rows2=subprocess.check_output([root/'probe'],input=stream).decode().splitlines()
gold=oracle(samples)
print(len(samples)*2,'calls',len(rows2),len(gold))
data=[]
for row,g in zip(rows2,gold,strict=True):
    raw,vis,guard,label=row.split('\t')
    assert label==g
    scans=tuple(tuple(map(int,x.split(','))) for x in raw.split())
    data.append((scans,vis,tuple(map(int,guard.split(','))),label))
cost=Counter()
stats=Counter()
phase='compile'
for j,items in enumerate(C):
    a,b=data[2*j:2*j+2]
    f=a[2]
    allow=f[0]<4096 and not f[7]
    blocks=[]
    n=0
    for item in items+[[b'\0']]:
        blocks.append((n,item))
        n+=len(item[0])
    test=compile_guard(a[0],blocks,cost,allow)
    assert test([0]*len(blocks))
    hit=test([len(m)-1 for _,m in blocks])
    stats.update(hit=hit,refusal=int(not allow),pair=int(f[6]>0),ordering=int(f[5]>0),differ=int(a[3]!=b[3]),hitpair=int(hit and f[6]>0),changed_tape=int(hit and a[0]!=b[0]))
    if hit:
        def norm(x):
            q,p,t,m,r,z,ok,e=x
            return (q,p,t,m,r,canon[z] if allow and q<165 else z,ok,e)
        assert list(map(norm,a[0]))==list(map(norm,b[0]))
        if a[1:]!=b[1:]:
            print('counter',j,samples[2*j:2*j+2],a[1:],b[1:])
            raise AssertionError
    elif j<8:print('miss',j,samples[2*j],f,a[3],b[3])
print(cost,stats,work)

