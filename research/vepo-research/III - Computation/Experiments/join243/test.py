import gzip,hashlib,sys,json,random,subprocess
from pathlib import Path
from collections import Counter
print(sys.version)
program=Path(sys.argv[1])
assert hashlib.sha256(program.read_bytes()).hexdigest()=='52e5b55fc048b7125f87d621fae539e513b650fdeee37176f11b3003f6422555'
rng=random.Random(235)
wallet=Counter()
def head(s,k):return f'{len(s)} {k}\n'.encode()
def panel(name,inputs):
    fresh=bytearray()
    edits=bytearray()
    joined=bytearray()
    docs=[]
    for x in inputs:
        if isinstance(x,bytes):
            s=x
            edits+=head(s,1)+s
            joined+=head(s,1)+s
        else:
            body=f'{len(x)}\n'.encode()
            p=0
            for i,j,repl in x:
                assert p<=i<j<=len(s)
                body+=f'{i} {j} {len(repl)}\n'.encode()
                p=j
            for i,j,repl in reversed(x):s=s[:i]+repl+s[j:]
            edits+=head(s,2)+body+s
            merged=[]
            for l,r,z in x:
                if merged and merged[-1][1]==l and not z:
                    p,_,v=merged.pop()
                    merged.append((p,r,v))
                else:merged.append((l,r,z))
            joined+=head(s,2)+f'{len(merged)}\n'.encode()+b''.join(f'{l} {r} {len(z)}\n'.encode() for l,r,z in merged)+s
        assert 1<=len(s)<=1024
        docs.append(s)
        fresh+=head(s,1)+s
    counts={}
    def execute(mode):
        wallet['parses']+=len(docs)
        assert wallet['parses']<=9000
        p=subprocess.run([program],input=fresh if mode=='fresh' else joined if mode.startswith('joined') else edits,capture_output=True,timeout=30,env={'joinedsoft':{'LAZY':'1','SKIP':'1','SOFT':'1'},'soft':{'LAZY':'1','SKIP':'1','SOFT':'1'},'skip':{'LAZY':'1','SKIP':'1'},'lazy':{'LAZY':'1'},'audit':{'LAZY':'1','AUDIT':'1'}}.get(mode,{}))
        assert p.returncode==0,(name,mode,p.stdout.count(b'\n'),p.stderr[:480])
        out=[r.split(b'\t') for r in p.stdout.split(b'\n')[:-1]]
        assert len(out)==len(docs)
        v=sum(int(r[1]) for r in out)
        m=list(map(int,p.stderr.split()[:29]))
        assert len(m)==29
        counts[mode]=m
        wallet['visits']+=v
        wallet['children']+=m[1]+m[16]+m[17]+m[25]+m[27]
        assert wallet['visits']<=7000000 and wallet['children']<=12000000
        print(name,mode,len(docs),v,sum(int(r[1]) for r in out[1::2]),*m[:3],*m[12:],m[10],flush=True)
        if mode=='audit':assert m[15]==m[17]
        if mode in ['lazy','skip','soft']:assert not any(m[:3])
        return out
    a=execute('fresh')
    b=execute('eager')
    u=execute('joined')
    v=execute('soft')
    w=execute('joinedsoft')
    def tokens(z):return [e for e in z[0].split() if not e.startswith((b'W',b'K'))]
    def marks(z):return [tuple(map(int,e[1:].split(b','))) for e in z[0].split() if e.startswith(b'W')]
    extra=0
    for i,(ref,s,j,r,t) in enumerate(zip(a,b,u,v,w)):
        assert s[1:]==r[1:] and j[1:]==t[1:] and tokens(s)==tokens(r) and tokens(j)==tokens(t)
        if i%2==0:assert s==j
        if s!=j:
            if tokens(s)!=tokens(j) or s[1:]!=j[1:]:
                wallet['parserdiff']+=1
                if wallet['parserdiff']<3:print('parser',name,i,docs[i-1],inputs[i],docs[i])
            else:
                sm=marks(s);jm=marks(j)
                assert len(sm)==len(jm)
                for x,y in zip(sm,jm):
                    if x==y:continue
                    assert x[:4]==y[:4] and x[5:]==y[5:] and x[4]==0 and y[4]==1 and not x[3]
                    extra+=1
        wallet['freshnodes']+=ref[-2]!=s[-2]
        wallet['freshissue']+=ref[-1]!=s[-1]
    print('extra',name,extra,flush=True)
    wallet['marks']+=extra
print('name mode docs visits new entries children marks zero queries returns audit paths pushes depth bytes samewidth jumps successes failures comparisons summary clones checks heap edits')
for n in (2,4,8,16,32,64,96):
    s=b'package p\n'+b'var a=1\n'*n+b'var b=3\n'
    panel('drop'+str(n),[s,[(i,i+8,b'') for i in range(10,len(s)-8,8)]])
    panel('sub'+str(n),[s,[(10,18,b'var a=2\n')]+[(i,i+8,b'') for i in range(18,len(s)-8,8)]])
rng=random.Random(243)
data=[]
for line in [b'func f(){return (a }\n',b'var = ;\n',b'var x = f(1,2\n',b'var x = []int{,1}\n',b'func g(a, b int { }\n',b'const a =\n']:
    s=b'package p\n'+line+b'var z=1\n'
    for i in range(1,len(s)):
        data.extend([s,[(max(0,i-2),i,b'a'),(i,min(i+3,len(s)),b'')]])
panel('edges',data)
data=[]
for _ in range(432):
    s=b'package p\n'+bytes(rng.choice(b' .*()\n{}=var 01@;/"') for _ in range(36))+b'\n'
    i=rng.randrange(1,len(s))
    a=rng.randrange(i)
    b=rng.randrange(i+1,len(s)+1)
    data.extend([s,[(a,i,b'x'),(i,b,b'')]])
panel('noise',data)
print(wallet)
