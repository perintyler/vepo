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

def families():
    prefix=b'package p\n'
    def decl(r,menu):
        return [prefix]+[v for i in range(r) for v in (b'var A%d = '%i,menu,b'\n')]
    h=[b'123',b'10i']
    yield 'saved',decl(3,h)
    yield 'positive',decl(7,h)
    yield 'reverse',decl(5,list(reversed(h)))
    yield 'four',decl(4,[b'123',b'1.2',b'10i',b"'x'"])
    yield 'mismatch',decl(4,[b'123',b'"x"'])
    yield 'keyword',decl(3,[b'true',b'iota'])
    yield 'fault',decl(4,h)+[b'func bad( {\n']
    yield 'branch',decl(4,h)+[b'var y = a[b](x)\n']
    yield 'mid',[prefix,b'var y = a[',h,b'](',h,b')\n']+decl(2,h)[1:]
    yield 'width',decl(60,h)
def oracle(samples):
    result=[]
    for i in range(0,len(samples),225):
        a=samples[i:i+225]
        stream=b''.join(str(len(s)).encode()+b'\n'+s for s in a)
        result+=subprocess.check_output([root.parent/'serial54'],input=stream).decode().splitlines()
    return [r.split('\t')[-1] for r in result]
def run(name,items):
    global phase,calls,canon
    blocks=[]
    n=0
    for item in items:
        m=item if isinstance(item,list) else [item]
        assert len({tuple(i for i,c in enumerate(v) if c==10) for v in m})==1
        assert len(set(map(len,m)))==1
        blocks.append((n,m))
        n+=len(m[0])
    blocks.append((n,[b'\0']))
    if name=='pairs':
        words=[(0,)+tuple(x for i in range(40) for x in (0,a,b,0))+(0,) for a,b in [(0,0),(1,0),(1,1),(0,1)]]
    elif name=='width':
        words=[tuple(j%k==0 and len(m)>1 for j,(_,m) in enumerate(blocks)) for k in range(1,7)]
        words=list(dict.fromkeys([(0,)*len(blocks)]+words))
    else:words=list(itertools.product(*(range(len(m)) for _,m in blocks)))
    samples=[b''.join(m[x] for x,(_,m) in zip(w,blocks))[:-1] for w in words]
    assert n<=1024 and all(len(s)==n and min(s)>0 and max(s)<128 for s in samples)
    if all(len(m)<=2 for i,m in blocks) and len(words)==2**sum(len(m)==2 for i,m in blocks):
        words=[words[i^(i>>1)] for i in range(len(words))]
        samples=[b''.join(m[x] for x,(_,m) in zip(w,blocks))[:-1] for w in words]
    assert calls+5*len(words)<=5000
    calls+=3*len(words)
    assert n<1024
    gold=oracle(samples)
    def feed(ids):
        stream=b''.join(f'{n} {k}\n'.encode()+s for s,k in ids)
        return [line.split('\t') for line in subprocess.check_output([root/'probe'],input=stream).decode().splitlines()]
    def read(row):
        raw,steps,guard,label=row
        scans=tuple(tuple(map(int,x.split(','))) for x in raw.split())
        flags,accepts,dec,slots,cache_hits,consulted=map(int,guard.split(','))
        return scans,flags,accepts,dec,slots,label,int(steps),cache_hits,consulted
    fresh=[read(row) for row in feed([(s,1) for s in samples])]
    chain=[read(row) for row in feed([(s,1 if not i else 2) for i,s in enumerate(samples)])]
    for arr in [fresh,chain]:assert [r[5] for r in arr]==gold
    print(name,len(words),n,'fresh',sum(r[6] for r in fresh),'chain',sum(r[6] for r in chain),'cache',sum(r[7] for r in fresh),sum(r[8] for r in fresh),'flags',sorted(set(r[1] for r in fresh)),flush=True)
    for allow in (False,True):
        canon=bulk if allow else base
        guards=[]
        cost=Counter()
        begin=work['compile']
        phase='compile'
        for j,(w,s) in enumerate(zip(words,samples)):
            for i,test,fold in guards:
                if test(w):
                    a=fresh[i]
                    b=fresh[j]
                    def norm(x):
                        q,p,t,m,r,z,ok,e=x
                        return (q,p,t,m,r,canon[z] if fold and q<165 else z,ok,e)
                    assert a[1:6]==b[1:6] and a[7:]==b[7:] and list(map(norm,a[0]))==list(map(norm,b[0]))
                    assert a[5]==gold[j]
                    break
            else:
                row=read(feed([(s,1)])[0])
                calls+=1
                assert row==fresh[j]
                scans,flags,accepts,dec,slots,label,steps,cache_hits,consulted=row
                fold=label=='clean' and not flags and accepts==1 and dec and not (allow and consulted)
                test=compile_guard(scans,blocks,cost,fold)
                assert test(w)
                guards.append((j,test,fold))
                cost.update(tape=len(scans),steps=steps,decisions=dec,slots=slots,fold=int(bool(fold)))
        cost['build']=work['compile']-begin
        print('fold' if allow else 'strict',len(guards),dict(cost),flush=True)
calls=0
for name,items in families():run(name,items)
print(calls,work)

