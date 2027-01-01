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
    if name=='huge':
        words=[tuple(j%k==0 and len(m)>1 for j,(_,m) in enumerate(blocks)) for k in range(1,7)]
        words=list(dict.fromkeys([(0,)*len(blocks)]+words))
    else:words=list(itertools.product(*(range(len(m)) for _,m in blocks)))
    samples=[b''.join(m[x] for x,(_,m) in zip(w,blocks))[:-1] for w in words]
    assert n<=1024 and all(len(s)==n and min(s)>0 and max(s)<128 for s in samples)
    calls+=3*len(words)-1
    assert calls<=4998
    gold=oracle(samples)
    stream=b''.join(f'{n} {k}\n'.encode()+s for i,s in enumerate(samples) for k in ([1] if not i else [0,2]))
    answers=iter(subprocess.check_output([root/'probe'],input=stream).decode().splitlines())
    cost=Counter()
    guards=[]
    tapes=set()
    paths=set()
    init=work['compile']
    for i,(s,w) in enumerate(zip(samples,words)):
        raw,steps,label=next(answers).split('\t')
        assert label==gold[i]
        e,label2=(steps,label) if not i else next(answers).split('\t')[1:]
        if label2!=label:cost['old_diff']+=1
        scans=tuple(tuple(map(int,x.split(','))) for x in raw.split())
        tapes.add(scans)
        log=[]
        phase='verify'
        for q,p,*expected in scans:
            got=walk(s,q,p,log)
            assert tuple(expected)==got,(s,q,p,expected,got)
        assert len(log)==int(steps)
        paths.add((tuple(log),scans))
        cost['fresh']+=len(log)
        cost['star']+=int(e)
        match=[]
        for a,test,ans in guards:
            hit=test(w)
            assert hit==(a==scans)
            if hit:match.append(ans)
        assert len(match)<=1
        if match:assert match==[label]
        else:
            phase='compile'
            test=compile_guard(scans,blocks,cost)
            assert test(w)
            guards.append((scans,test,label))
            cost['savedroot']+=len(log)
        if name in ('octal','one','failed','shift'):print(s,tuple(j for j,(a,_,_) in enumerate(guards) if scans==a),label)
    assert next(answers,None) is None
    assert len(guards)==len(tapes)
    cost.update(build=work['compile']-init)
    print(name,len(words),n,len(set(gold)),len(paths),len(tapes),dict(cost),flush=True)
calls=1
phase='demo'
for s in [b' 1;',b'11;',b'  @;',b"'x@;"]:
    print('entry',s,walk(s,0,0,[]))
for name,items in families():run(name,items)
print('total including smoke',calls,work)

