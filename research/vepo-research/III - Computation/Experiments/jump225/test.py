import subprocess,sys,os,gzip,json,random,hashlib
from pathlib import Path
from collections import Counter
print(sys.version,flush=True)
new,ref=map(Path,sys.argv[1:])
here=Path(__file__).parent
assert hashlib.sha256(ref.read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
print(hashlib.sha256(new.read_bytes()).hexdigest(),flush=True)
with gzip.open(here.parent/'split206'/'raw1.json.gz') as f:rows=json.load(f)
with gzip.open(here.parent/'leaf215'/'payload1.json.gz') as f:live=json.load(f)
assert live['entries'][:64]==rows['samples'][:64]
mix=[s.encode() for s in rows['samples']]
wallet=Counter()
names='size calls eligible bypass tests cmp fill copy evict hits inter shifted lf advance shadow fail docs'.split()
def panel(name,docs,force=False):
    data=b''.join(f'{len(s)} 1\n'.encode()+s for s in docs)
    def run(opts=None):
        wallet['documents']+=len(docs)
        assert wallet['documents']<=10000
        cmd=[ref if opts is None else new]+(['force'] if force else [])
        out=subprocess.run(cmd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,env={} if opts is None else {x:'1' for x in opts})
        assert out.returncode==0,(name,opts,out.returncode,out.stderr[:500])
        P=out.stdout.split(b'\n')[:-1]
        assert len(P)==len(docs)
        tapes=[]
        work=0
        for line in P:
            a,n,c,b=line.split(b'\t')
            work+=int(n)
            tapes.append((a,c,b))
        wallet['visits']+=work
        assert wallet['visits']<=8000000
        return tapes,work,dict(zip(names,map(int,out.stderr.split()),strict=True)) if opts!=None else {}
    T,V,_=run()
    for opts in [[],['JUMP','SHADOW'],['JUMP'],['JUMP','ONE']]:
        S,U,M=run(opts)
        assert T==S,(name,opts,next(i for i,(a,b) in enumerate(zip(T,S)) if a!=b))
        if not opts:assert V==U and not M['hits']
        elif 'SHADOW' in opts:
            assert V==U and M['shadow']==M['advance']+M['hits']
            seen=M
        else:
            assert V-U==M['advance']+M['hits']
            if 'ONE' not in opts:assert seen==dict(M,shadow=V-U)
            print(name,int(force),len(opts),V,U,*M.values(),flush=True)
print('panel force modes prior new',' '.join(names))
rand=random.Random(225)
shift=[b'package p\n'+b'\n'*(i%4)+b' '*i+b'var X = /*aa\nbb*/ 12\nfunc foo( { \n' for i in range(64)]
long=[b'package p\nvar ZZ'+str(i).encode()+b'w'*120+b' = 1\n' for i in range(64)]
bad=[b'package p\nvar b = \0\n', 'package p\nvar 名 = 1\n'.encode()]*5
noise=[bytes(rand.choice(b' ()\n\tifw12/"{}*;:._') for _ in range(rand.randint(1,125))) for i in range(180)]
for f in [False,True]:
    for name,docs in [('live',mix[:64]),('pivots',[mix[i] for i in [1,2,4,5]]),('controls',mix[64:]),('shift',shift),('long',long),('ineligible',bad),('noise',noise)]:
        panel(name,docs,f)
print(wallet)
