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
            i,j,repl=x
            assert 0<=i<=j<=len(s)
            s=s[:i]+repl+s[j:]
            edits+=head(s,2)+f'{i} {j} {i+len(repl)}\n'.encode()+s
        assert 1<=len(s)<=1024
        docs.append(s)
        fresh+=head(s,1)+s
    counts={}
    def execute(mode):
        wallet['parses']+=len(docs)
        assert wallet['parses']<=12000
        p=subprocess.run([program],input=fresh if mode=='fresh' else edits,capture_output=True,timeout=30,env={'skip':{'LAZY':'1','SKIP':'1'},'lazy':{'LAZY':'1'},'audit':{'LAZY':'1','AUDIT':'1'}}.get(mode,{}))
        assert p.returncode==0,(name,mode,p.stdout.count(b'\n'),p.stderr[:480])
        out=[r.split(b'\t') for r in p.stdout.split(b'\n')[:-1]]
        assert len(out)==len(docs)
        v=sum(int(r[1]) for r in out)
        m=list(map(int,p.stderr.split()[:24]))
        assert len(m)==24
        counts[mode]=m
        wallet['visits']+=v
        wallet['children']+=m[1]+m[16]+m[17]
        assert wallet['visits']<=8000000 and wallet['children']<=15000000
        print(name,mode,len(docs),v,*m[:3],*m[12:],flush=True)
        if mode=='audit':assert m[15]==m[17]
        if mode in ['lazy','skip']:assert not any(m[:3])
        return out
    a=execute('fresh')
    b=execute('eager')
    for mode in ['lazy','audit']:
        c=execute(mode)
        for i,(u,w) in enumerate(zip(b,c)):
            assert u==w,(name,i,mode,inputs[i],u[0][:240],w[0][:240])
    c=execute('skip')
    assert counts['skip'][22]==counts['eager'][22]
    assert counts['skip'][23]<=counts['eager'][23]
    for i,(u,w) in enumerate(zip(b,c)):
        assert u[1:]==w[1:],(name,i)
        a0=u[0].split()
        j=0
        for token in w[0].split():
            if token.startswith(b'K'):
                dep=int(token[1:])
                assert j and a0[j-1].startswith(b'W')
                pos,d,idx,width,mark,sym=map(int,a0[j-1][1:].split(b','))
                assert d==dep and not width and mark
                top=j
                while j<len(a0) and a0[j].startswith(b'W'):
                    pp,dd,_,ww,mm,_=map(int,a0[j][1:].split(b','))
                    if dd<=dep:break
                    assert pp==pos and not ww and mm
                    wallet['omitted']+=1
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
print('panel policy docs visits entries children marks zero queries returns audit paths pushes depth bytes samewidth jumps successes failures')
bases=[b'package p\nvar a=0\n',b'package p\nfunc f(){return (1}\n',b'package p\n/*\n*/var x = @\n',b'package p\nfunc(){\n',b'\n\n',b'var v = "']
data=[]
for s in bases:
    for i in range(len(s)+1):
        for end,word in [(i,b'\n'),(i,b'X'),(i,b''),(min(len(s),i+1),b''),(min(len(s),i+4),b'\n  '),(len(s),b'!')]:
            data.extend([s,(i,end,word)])
panel('edges',data)
data=[]
for r in range(20):
    s=rng.choice(bases)
    data.append(s)
    for rep in range(24):
        i=rng.randrange(len(s)+1)
        j=rng.randrange(i,len(s)+1)
        word=bytes(rng.choice(b' .,*()\n{}=var 123456789@;/"') for _ in range(rng.randrange(12)))
        if not (i or j<len(s) or word):word=b'0'
        data.append((i,j,word))
        s=s[:i]+word+s[j:]
panel('mutate',data)
def transition(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    j=0
    while j<min(len(a),len(b))-i and a[-1-j]==b[-1-j]:j+=1
    return i,len(a)-j,b[i:len(b)-j]
def chain(name,docs):
    panel(name,[docs[0]]+[transition(a,b) for a,b in zip(docs,docs[1:])])
with gzip.open(Path(__file__).parent.parent/'split206/raw1.json.gz') as f:rows=json.load(f)
chain('live',[s.encode() for s in rows['samples'][:64]])
for tag,fmt in [('front',lambda n:b' '*n+b'package p\n'+b'var a=1\n'*95),('back',lambda n:b'package p\n'+b'var a=1\n'*95+b'\n'*n),('inside',lambda n:b'package p\n'+b'var a=1\n'*47+b'var z='+(b'9'*n)+b'\n'+b'var a=1\n'*47)]:
    chain(tag,[fmt(n) for n in range(1,34)])
chain('identity',[bases[0]]*8)
for n in (2,4,8,16,32,64,96):
    prefix=b'package p\n'+b'var a=1\n'*n
    for tag,z,suffix in [('comment',b'//',b'var q=3\npackage p\n'),('keyword',b'p',b'ackage p\nvar k=2\n'),('equal',b'package',b' p\nvar k=2\n'),('erase',b'',b'package p\nvar k=2\n'),('malformed',b'//',b'var q=3\npackage p\nvar k = )\n'),('cut',b'/*',b'*/package p\n')]:
        panel(tag+str(n),[prefix+suffix,(0,len(prefix),z)])
print(wallet)

