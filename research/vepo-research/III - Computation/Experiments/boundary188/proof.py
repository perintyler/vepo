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
def compile_guard(scans,blocks,cost):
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
                if setmark:M=i==m and val==z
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
    check.graph=nodes,root
    return check
def families():
    prefix=b'package p\n'
    def decl(r,menu):
        return [prefix]+[v for i in range(r) for v in (b'var A%d = '%i,menu,b'\n')]
    h=[b'0xFF',b'1234']
    yield 'radix',decl(8,h)
    yield 'recovery',decl(7,h)+[b'func f( {\n']
    yield 'octal',[prefix,b'var X = ',[b'0',b'1'],[b'7',b'8'],b'\n']
    yield 'many',[prefix]+[v for i in range(3) for v in (b'var X = ',[b'0',b'1'],[b'7',b'8'],b'\n')]
    yield 'keyword',[prefix,b'var ',[b'foo',b'for',b'ifx',b'faq',b'bar',b'qwt'],b' = 3\n']
    yield 'miss',decl(6,[b'1234',b'1.23'])
    yield 'syntax',decl(5,[b'1234',b')   '])
    yield 'shift',[prefix,b'var A =',[b' 1;',b'11;'],b'\n']
    yield 'failed',[prefix,b'var A =',[b'  @;',b"'x@;"],b'\n']
    yield 'eof',[prefix,b'var A = ',h]
    yield 'one',[prefix,b'var A = ',[b'0xFF',b'1234',b'0o77',b'0b11',b'1_22',b'0000',b'0009',b'0777',b'1.00',b'3e-2',b'1i  ']]
    yield 'huge',decl(60,h)
    yield 'pairs',[prefix]+[v for i in range(40) for v in (b'var X = ',[b'0',b'1'],[b'7',b'8'],b'\n')]
def oracle(samples):
    result=[]
    for i in range(0,len(samples),225):
        a=samples[i:i+225]
        stream=b''.join(str(len(s)).encode()+b'\n'+s for s in a)
        result+=subprocess.check_output([root.parent/'serial54'],input=stream).decode().splitlines()
    return [r.split('\t')[-1] for r in result]
def run(name,items):
    global phase,calls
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
    elif name=='huge':
        words=[tuple(j%k==0 and len(m)>1 for j,(_,m) in enumerate(blocks)) for k in range(1,7)]
        words=list(dict.fromkeys([(0,)*len(blocks)]+words))
    else:words=list(itertools.product(*(range(len(m)) for _,m in blocks)))
    samples=[b''.join(m[x] for x,(_,m) in zip(w,blocks))[:-1] for w in words]
    assert n<=1024 and all(len(s)==n and min(s)>0 and max(s)<128 for s in samples)
    if all(len(m)<=2 for i,m in blocks) and len(words)==2**sum(len(m)==2 for i,m in blocks):
        words=[words[i^(i>>1)] for i in range(len(words))]
        samples=[b''.join(m[x] for x,(_,m) in zip(w,blocks))[:-1] for w in words]
    assert calls+3*len(words)<=5000
    calls+=2*len(words)
    cost=Counter()
    guards=[]
    answers=[]
    init=work['compile']
    phase='compile'
    for w,s in zip(words,samples):
        for test,ans in guards:
            if test(w):
                answers.append(ans)
                break
        else:
            calls+=1
            raw,steps,answer=subprocess.check_output([root/'probe'],input=f'{n} 1\n'.encode()+s).decode().rstrip('\n').split('\t')
            scans=tuple(tuple(map(int,x.split(','))) for x in raw.split())
            test=compile_guard(scans,blocks,cost)
            assert test(w)
            guards.append((test,answer))
            cost.update(steps=int(steps),tape=len(scans))
            answers.append(answer)
            if name=='pairs' and len(guards)==1:
                nodes,j=test.graph
                for k in range(40):
                    i,(zero,one)=nodes[j]
                    assert i==2+4*k
                    assert nodes[zero]==(i+1,(one,0))
                    j=one
                assert j==1 and len(nodes)==82
                print('structure verified',3**40,2**40)
                print('pairs first',cost,work['compile']-init)
                for k in range(40):
                    u=list(words[0])
                    u[4*k+3]=1
                    assert not test(u)
                    u[4*k+2]=1
                    assert test(u)
    if name=='huge':assert guards[0][0].graph==([None,None],1)
    gold=oracle(samples)
    assert gold==answers
    stream=b''.join(f'{n} {1 if not i else 2}\n'.encode()+s for i,s in enumerate(samples))
    lines=subprocess.check_output([root/'probe'],input=stream).decode().splitlines()
    for line,answer in zip(lines,gold,strict=True):
        _,steps,label=line.split('\t')
        cost['chain']+=int(steps)
        cost['mismatch']+=int(answer!=label)
    cost.update(build=work['compile']-init,bytes=n*len(words))
    print(name,len(words),len(guards),dict(cost),flush=True)
calls=0
for name,items in families():run(name,items)
print('total',calls,work)

