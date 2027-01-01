import itertools,ast,json,sys,hashlib,subprocess
from pathlib import Path
from collections import Counter
table=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(table).hexdigest()=='3e1c03abe71d6859f48db911d67c6d3598d05ed6d68166ecae1a1ed48df43682'
def decode(name):
    return ast.literal_eval('['+table.decode().split('static '+name+':')[1].split('=')[1].split('[',1)[1].split('];')[0].replace('&','')+']')
rows,masks,steps=map(decode,['ROWS','MASKS','STEPS'])
def fixture(tag,r):
    s=b'package p\n'
    m=[]
    for _ in range(r):
        p=len(s)+3
        s+=b'/*x\n | */\n'
        m.extend([(p,b'\n ',b' \n'),(p+3,b'\n',b' ')])
    if tag in ('opposite','mixed'):
        p=len(s)
        s+=b'//a\n |\n*/\n'
        m.extend([(p+1,b'/',b'*'),(p+3,b'\n ',b' \n')])
    if tag=='duplicates':m.insert(0,(8,b'p',b'p'))
    if tag=='negative':
        s+=b'var x = 0\n'
        m.append((s.index(b'0'),b'0',b')'))
    if tag=='wide':
        s+=b'/*x'
        for _ in range(80):
            m.append((len(s),b'\n ',b' \n'))
            s+=b'\n |'
        s+=b'\n*/\nvar x = )\n'
    if tag=='broken':s+=b'var x = )\n'
    def put(x):
        b=bytearray(s)
        for bit,(p,a,c) in zip(x,m,strict=True):
            assert bytes(b[p:p+len(a)]) in (a,c) and len(a)==len(c)
            b[p:p+len(a)]=a if bit=='0' else c
        return bytes(b)
    d=len(m)
    vectors=(['0'*d]+[''.join(str(int(j%(k+1)==0)) for j in range(d)) for k in range(6)]
             if d==80 else map(''.join,itertools.product('01',repeat=d)))
    defaults=''.join(str(int(s[p:p+len(a)]!=a)) for p,a,b in m)
    assert put(defaults)==s
    return m,{x:put(x) for x in vectors},defaults
cases={tag:fixture(tag,r) for tag,r in zip('one two broken opposite mixed duplicates negative wide'.split(),[1,2,3,0,2,1,0,0])}
inputs=[s for m,v,d in cases.values() for s in v.values()]
assert len(inputs)<=240
stream=b''.join(str(len(s)).encode()+b'\n'+s for s in inputs)
path=Path(sys.argv[3])
path.joinpath('inputs.bin').write_bytes(stream)
answers=subprocess.run([sys.argv[2]],input=stream,stdout=subprocess.PIPE,check=True).stdout
path.joinpath('observed.txt').write_bytes(answers)
lines=answers.decode().splitlines()
assert len(lines)==len(inputs)
out=iter(lines)
total=Counter()
def observation(s,line,menus):
    starts,msgs,issue=line.split('\t')
    w=Counter(calls=1,messages=int(msgs),bytes=len(s))
    offsets=[0]+[i+1 for i,c in enumerate(s) if c==10]
    n=len(s)
    events=[]
    def scan(state,p,kw):
        token=p
        mark=0
        events.append((p,None,False))
        while True:
            assert total['steps']+w['steps']<50000 and w['steps']<32*(n+1)+256
            w['steps']+=1
            c=s[p] if p<n else 0
            for end,code,idx,a in steps[rows[state+165*kw]]:
                w['ranges']+=1
                if c<=end:break
            else:raise AssertionError
            if c:events.append((p,masks[idx],not kw and state in (9,10) and code==11 and a==0))
            mark=a or mark
            if code==0:
                if not mark and not kw and c:events.append((p,1<<c,False))
                if mark==1 and not kw:
                    w['keywords']+=1
                    scan(0,token,True)
                return
            p+=bool(c)
            if code<0:
                assert not mark and c
                token=p
            state=abs(code)-1
    assert starts
    for start in starts.split():
        state,row,col=map(int,start.split(','))
        p=offsets[row]+col
        assert p<=n and state<165 and (row+1==len(offsets) or p<offsets[row+1])
        w['starts']+=1
        scan(state,p,False)
    w['events']=len(events)
    allowed=[1<<10 if c==10 else (1<<128)-2-(1<<10) for c in s]
    mobile=[None]*n
    for p,mask,plain in events:
        if p<n:
            if mask is not None:allowed[p]&=mask
            mobile[p]=plain and mobile[p] is not False
    reset=False
    for p in reversed(range(n)):
        if not mobile[p]:reset=False
        elif not reset:
            mobile[p]=False
            reset=s[p]==10
    def accepts(p,word):
        delta=0
        for j,b in enumerate(word,p):
            w['tests']+=1
            if not mobile[j] and delta:return False
            if mobile[j] and {s[j],b}=={10,32}:delta+=(1 if b==10 else -1)
            elif not allowed[j]>>b&1:return False
        return not delta
    alt=[(p,b if s[p:p+len(a)]==a else a) for p,a,b in menus]
    fixed=[i for i,(p,b) in enumerate(alt) if not accepts(p,b)]
    order=rank(s,events,alt,w)
    assert sorted(order)==fixed,(s,fixed,order)
    total.update(w)
    return dict(issue=issue,fixed=fixed,rank=order,w=w)
def rank(s,events,alt,w):
    # Independent full singleton counterfactual at each cut, count before column.
    order={}
    n=len(s)
    flipped=[s[:p]+b+s[p+len(b):] for p,b in alt]
    def charge():
        assert total['checks']+w['checks']<5000000
        w['checks']+=1
    def cut(c):
        w['cuts']+=1
        for f in (lambda b:b.count(10,0,c),lambda b:b.rfind(b'\n',0,c)):
            for i,b in enumerate(flipped):
                charge()
                if f(b)!=f(s):order[i]=None
    seen=set()
    cut(n)
    for p,mask,plain in events:
        if p==n:continue
        if mask is not None:
            seen.add(p)
            for i,b in enumerate(flipped):
                charge()
                if not (plain and {s[p],b[p]}=={10,32}) and not mask>>b[p]&1:order[i]=None
        if not plain:
            cut(p);cut(p+1)
    for p in range(n):
        if p not in seen:cut(p);cut(p+1)
    return list(order)
assert rank(b'\n  \n\n',[(3,None,False)],[(0,b' \n'),(2,b'\n ')],Counter())==[1,0]
assert rank(b'\n \n',[],[(0,b' '),(1,b'\n')],Counter())==[0,1]
def transcript(obs,mode,defaults):
    stack=['*'*len(next(iter(obs)))]
    w=Counter()
    seen=set()
    trace=[]
    while stack:
        region=stack.pop()
        x=''.join(d if a=='*' else a for a,d in zip(region,defaults,strict=True))
        rec=obs[x]
        fixed=list(region)
        fresh=[]
        order=rec['rank' if mode=='rank' else 'fixed']
        if mode=='reverse':order=order[::-1]
        for i in order:
            if fixed[i]=='*':
                fixed[i]=str(1-int(x[i]))
                stack.append(''.join(fixed))
                fixed[i]=x[i]
                fresh.append(i)
        w.update(rec['w'])
        w['splits']+=len(fresh)
        w['trimmed']+=sum(c!='*' for c in fixed)!=len(order)
        if mode=='rank':assert not w['trimmed']
        for z,row in obs.items():
            if all(a in ('*',b) for a,b in zip(fixed,z,strict=True)):
                assert z not in seen and row['issue']==rec['issue']
                seen.add(z)
        trace.append([region,x,''.join(fixed),fresh,rec['issue']])
    assert set(obs)==seen
    return trace,w
receipts={}
for tag,(menus,v,defaults) in cases.items():
    obs={x:observation(s,next(out),menus) for x,s in v.items()}
    print(tag,len(v),'issues',sum(r['issue']!='clean' for r in obs.values()),'labels',sorted(set(r['issue'] for r in obs.values())))
    tr={}
    for mode in ('address','reverse','rank'):
        tr[mode],w=transcript(obs,mode,defaults)
        print(mode,*[w[k] for k in 'calls trimmed bytes messages starts steps ranges tests events cuts checks splits'.split()])
    receipts[tag]=dict(defaults=defaults,observations=obs,transcripts=tr)
print('oracle',total)
path.joinpath('records.json').write_text(json.dumps(receipts,sort_keys=True)+'\n')

