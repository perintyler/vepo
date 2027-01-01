import gzip,hashlib,sys,json,random,subprocess
from pathlib import Path
from collections import Counter
print(sys.version)
program=Path(sys.argv[1])
assert hashlib.sha256(program.read_bytes()).hexdigest()=='8dc446f80e391cdf1a932cffb9a0a12901deda95a3a425a39d68d0b833886643'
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
    def execute(mode):
        wallet['parses']+=len(docs)
        assert wallet['parses']<=1500
        p=subprocess.run([program],input=fresh if mode=='fresh' else edits,capture_output=True,timeout=30,env={'lazy':{'LAZY':'1'},'audit':{'LAZY':'1','AUDIT':'1'}}.get(mode,{}))
        assert p.returncode==0,(name,mode,p.stdout.count(b'\n'),p.stderr[:480])
        out=[r.split(b'\t') for r in p.stdout.split(b'\n')[:-1]]
        assert len(out)==len(docs)
        v=sum(int(r[1]) for r in out)
        m=list(map(int,p.stderr.split()[:21]))
        wallet['visits']+=v
        wallet['children']+=m[1]+m[16]+m[17]
        assert wallet['visits']<=5000000 and wallet['children']<=10000000
        print(name,mode,len(docs),v,int(out[1][1]),*m[:3],*m[12:],flush=True)
        if mode=='audit':assert m[15]==m[17]
        if mode=='lazy':assert not any(m[:3])
        return out
    a=execute('fresh')
    b=execute('eager')
    for mode in ['lazy','audit']:
        c=execute(mode)
        for i,(u,w) in enumerate(zip(b,c)):
            assert u==w,(name,i,mode,inputs[i],u[0][:240],w[0][:240])
    for t in [-2,-1]:
        diffs=[i for i,(u,w) in enumerate(zip(a,b)) if u[t]!=w[t]]
        print('diff',t,len(diffs),diffs[:5])
        if diffs:
            i=diffs[0]
            print('example',docs[i-1],inputs[i],docs[i],a[i][-1],b[i][-1])
print('panel policy docs visits new entries children marks zero queries returns audit paths pushes depth bytes samewidth')
for n in (2,4,8,16,32,64,96):
    prefix=b'package p\n'+b'var a=1\n'*n
    for tag,z,suffix in [('comment',b'//',b'var q=3\npackage p\n'),('keyword',b'p',b'ackage p\nvar k=2\n'),('equal',b'package',b' p\nvar k=2\n'),('erase',b'',b'package p\nvar k=2\n'),('malformed',b'//',b'var q=3\npackage p\nvar k = )\n'),('cut',b'/*',b'*/package p\n')]:
        panel(tag+str(n),[prefix+suffix,(0,len(prefix),z)])
print(wallet)
