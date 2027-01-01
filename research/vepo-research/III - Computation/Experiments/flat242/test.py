import gzip,hashlib,sys,json,random,subprocess
from pathlib import Path
from collections import Counter
print(sys.version)
program=Path(sys.argv[1])
print(hashlib.sha256(program.read_bytes()).hexdigest())
rng=random.Random(235)
wallet=Counter()
def head(s,k):return f'{len(s)} {k}\n'.encode()
def panel(name,inputs):
    fresh=bytearray()
    edits=bytearray()
    docs=[]
    for x in inputs:
        if isinstance(x,bytes):
            s=x
            edits+=head(s,1)+s
        else:
            body=f'{len(x)}\n'.encode()
            p=0
            for i,j,repl in x:
                assert p<=i<j<=len(s)
                body+=f'{i} {j} {len(repl)}\n'.encode()
                p=j
            for i,j,repl in reversed(x):s=s[:i]+repl+s[j:]
            edits+=head(s,2)+body+s
        assert 1<=len(s)<=1024
        docs.append(s)
        fresh+=head(s,1)+s
    counts={}
    def execute(mode):
        wallet['parses']+=len(docs)
        assert wallet['parses']<=12000
        p=subprocess.run([program],input=fresh if mode=='fresh' else edits,capture_output=True,timeout=30,env={'soft':{'LAZY':'1','SKIP':'1','SOFT':'1'},'skip':{'LAZY':'1','SKIP':'1'},'lazy':{'LAZY':'1'},'audit':{'LAZY':'1','AUDIT':'1'}}.get(mode,{}))
        assert p.returncode==0,(name,mode,p.stdout.count(b'\n'),p.stderr[:480])
        out=[r.split(b'\t') for r in p.stdout.split(b'\n')[:-1]]
        assert len(out)==len(docs)
        v=sum(int(r[1]) for r in out)
        m=list(map(int,p.stderr.split()[:29]))
        assert len(m)==29
        counts[mode]=m
        wallet['visits']+=v
        wallet['children']+=m[1]+m[16]+m[17]+m[25]+m[27]
        assert wallet['visits']<=8000000 and wallet['children']<=15000000
        print(name,mode,len(docs),v,*m[:3],*m[12:],m[10],flush=True)
        if mode=='audit':assert m[15]==m[17]
        if mode in ['lazy','skip','soft']:assert not any(m[:3])
        return out
    a=execute('fresh')
    b=execute('eager')
    for mode in ['lazy','audit']:
        c=execute(mode)
        for i,(u,w) in enumerate(zip(b,c)):
            assert u==w,(name,i,mode,inputs[i],u[0][:240],w[0][:240])
    for policy in ['skip','soft']:
        c=execute(policy)
        assert counts[policy][22]==counts['eager'][22]
        assert counts[policy][23]<=counts['eager'][23]
        for i,(u,w) in enumerate(zip(b,c)):
            assert u[1:]==w[1:],(name,i)
            a0=u[0].split()
            j=0
            for token in w[0].split():
                if token.startswith(b'K'):
                    dep=int(token[1:])
                    assert j and a0[j-1].startswith(b'W')
                    pos,d,idx,width,mark,sym,_=map(int,a0[j-1][1:].split(b','))
                    assert d==dep and not width and mark
                    top=j
                    while j<len(a0) and a0[j].startswith(b'W'):
                        pp,dd,_,ww,mm,_,reject=map(int,a0[j][1:].split(b','))
                        if dd<=dep:break
                        assert pp==pos and not ww and (mm or (policy=='soft' and reject))
                        if not mm:wallet['rejected_only']+=1
                        wallet['omitted_'+policy]+=1
                        j+=1
                    assert j>top
                else:
                    assert j<len(a0) and a0[j]==token,(name,i,j,a0[j:j+5],token)
                    j+=1
            assert j==len(a0)
    for t in [-2,-1]:
        diffs=[i for i,(u,w) in enumerate(zip(a,b)) if u[t]!=w[t]]
        print('diff',t,len(diffs),diffs[:5])
        if diffs:
            i=diffs[0]
            print('example',docs[i-1],inputs[i],docs[i],a[i][-1],b[i][-1])
print('panel policy docs visits entries children marks zero queries returns audit paths pushes depth bytes samewidth jumps successes failures comparisons summary clones checks heap edits')
bases=[b'package p\nvar a=0\n',b'package p\nfunc f(){return (1}\n',b'package p\n/*\n*/var x = @\n',b'package p\nfunc(){\n',b'\n\n',b'var v = "']
rng=random.Random(241)
def script(s,keep):
    p=0
    out=[]
    while p<len(s):
        i=p+rng.randrange(keep)
        if i>=len(s):break
        j=min(len(s),i+rng.randrange(1,5))
        word=bytes(rng.choice(b' .,*()\n{}=var 123456789@;/"') for _ in range(rng.randrange(6)))
        out.append((i,j,word))
        p=j
    if len(s)==sum(j-i-len(w) for i,j,w in out):
        a,b,_=out[-1]
        out[-1]=(a,b,b'x')
    return out
for keep in [1,4]:
    data=[]
    for rep in range(42):
        s=rng.choice(bases)
        data.append(s)
        for i in range(8):
            x=script(s,keep)
            for a,b,z in reversed(x):s=s[:a]+z+s[b:]
            data.append(x)
    panel('adjacent' if keep==1 else 'mixed',data)
def chain(docs):
    return [docs[0]]+[[(j,j+1,bytes([y])) for j,(x,y) in enumerate(zip(a,b)) if x!=y] for a,b in zip(docs,docs[1:])]
with gzip.open(Path(__file__).parent.parent/'split206/raw1.json.gz') as f:rows=json.load(f)
live=[s.encode() for s in rows['samples'][:64]]
assert len(set(map(len,live)))==1
panel('live',chain(live))
panel('dense',chain([b'package p\n'+(b'var '+bytes([65+i%24])+b'=0;\n')*90 for i in range(15)]))
panel('tail',chain([b'package p\n'+b'var a=1\n'*90+b'var z='+bytes([48+i%9])+b'\n' for i in range(20)]))
panel('identity',chain([bases[0]]*8))
for n in [2,8,32,96]:
    prefix=b'package p\n'+b'var a=1\n'*n
    suffix=b' p\nvar a=1\n'
    panel('equal'+str(n),[prefix+suffix,[(0,len(prefix),b'package')]])
    prefix=b'package p\n'+b'func f(){return (1}\n'*(n//2)
    panel('broken'+str(n),[prefix+suffix,[(0,len(prefix),b'package')]])
    s=b'package p\n'+b'var a=1\n'*n
    panel('chain'+str(n),[s,[(i,i+8,b'') for i in range(10,len(s),8)]])
for i,line in enumerate([b'func f(){return (a }\n',b'var = ;\n',b'var x = f(1,2\n',b'var x = []int{,1}\n',b'func g(a, b int { }\n',b'const a =\n']):
    prefix=b'package p\n'+line*30
    panel('fragile'+str(i),[prefix+b' p\nvar a=1\n',[(0,len(prefix),b'package')]])
print(wallet)
