import subprocess,sys,os,gzip,json,random,hashlib
from pathlib import Path
from collections import Counter
print(sys.version,flush=True)
new=Path(sys.argv[1])
from alg import *
print(hashlib.sha256(new.read_bytes()).hexdigest())
here=Path(__file__).parent
with gzip.open(here.parent/'split206'/'raw1.json.gz') as f:rows=json.load(f)
with gzip.open(here.parent/'leaf215'/'payload1.json.gz') as f:live=json.load(f)
assert live['entries'][:64]==rows['samples'][:64]
mix=[s.encode() for s in rows['samples']]
wallet=Counter()
names='size calls eligible bypass tests cmp fill copy evict hits hitbytes positions lf advance shadow fail docs blocksize reads writes apps avoided joins drops work resets'.split()

def panel(name,docs):
    packets=[]
    def trial(mode,flags):
        packet=b''.join(choice(docs[i-1] if i else None,s,mode)[0] for i,s in enumerate(docs))
        wallet['docs']+=len(docs)
        assert wallet['docs']<12000
        p=subprocess.run([new],capture_output=True,input=packet,env={k:'1' for k in flags+['JUMP','BLOCK']},timeout=25)
        assert p.returncode==0,(name,mode,flags,p.stderr[:500])
        a=[s.split(b'\t') for s in p.stdout.split(b'\n')[:-1]]
        assert len(a)==len(docs)
        v=sum(int(z[1]) for z in a)
        wallet['visits']+=v
        assert wallet['visits']<=8000000
        vals=list(map(int,p.stderr.split()[:21]))
        wallet['child']+=vals[1]+vals[3]+vals[16]
        if 'LAZY' in flags:
            assert not (vals[3] or vals[5] or vals[9])
            if 'UNITS' in flags:assert vals[13]==vals[15]
            else:assert not (vals[0] or vals[1] or vals[2])
        assert wallet['child']<=15000000
        print(name,mode,'+'.join(flags) or '-',v,*vals,flush=True)
        return a
    full=trial('full',[])
    wide=trial('merge',[])
    direct=trial('merge',['UNITS'])
    batch=trial('merge',['UNION'])
    check=trial('merge',['UNION','UNITS'])
    lazy=trial('merge',['LAZY'])
    mirror=trial('merge',['LAZY','UNITS'])
    assert direct==batch==check==lazy==mirror,name
    def diffs(a,b):return [sum(x[i]!=y[i] for x,y in zip(a,b)) for i in [-2,-1]]
    print('fresh diffs',name,diffs(direct,full),diffs(wide,full))
print('panel mode policy visits entries children native_marks children_batch rounds marked edits zero_edges audit clones changes index moves queries reuse oracle paths pushes depth size prior')
rand=random.Random(225)
shift=[b'package p\n'+b'\n'*(i%4)+b' '*i+b'var X = /*aa\nbb*/ 12\nfunc foo( { \n' for i in range(64)]
long=[b'package p\nvar ZZ'+f'{i:02d}'.encode()+b'w'*120+b' = 1\n' for i in range(64)]
bad=[b'package p\nvar b = \0\n', b'package p\nvar b = \xff\n']*5
noise=[bytes(rand.choice(b' ()\n\tifw12/"{}*;:._') for _ in range(72)) for i in range(180)]

import itertools
gray=[sorted(mix[:64])[j^(j>>1)] for j in range(64)]
assert all(1<=sum(x!=y for x,y in zip(a,b))<=3 for a,b in zip(gray,gray[1:]))
lf=[b'package p\nfunc f(){'+bytes(10 if b else 32 for b in w)+b'var x = 1; _ = x }\n' for w in itertools.product([0,1],repeat=6)]
common=b'cnzb7E_1Px29q7R_wz2C225I'
bulk=[b'package p\nvar Z'+f'{i:04d}'.encode()+common*7+b' = 7\n' for i in range(64)]
rnd=[b'package p\nvar Z'+bytes(rand.choice(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(150))+b' = 7\n' for _ in range(64)]
space=[b'package p\n'+b' \n   \n  '*16+b'var Z'+f'{i:03d}'.encode()+b' = 7\n' for i in range(32)]
comment=[b'package p\n/*'+f'{i:04d}'.encode()+b'ab\ncde12'*16+b'*/ var Z = 4\n' for i in range(32)]
literal=[b'package p\nvar Z = "' +f'{i:04d}'.encode()+common*7+b'"\n' for i in range(64)]
def stems(n):
    tail=bytes(rand.choice(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(n))
    return [b'package p\nvar ZZ'+f'{i:02d}'.encode()+tail+b' = 7\n' for i in range(32)]
switch=[b'package p\nvar Z'+f'{i:03d}'.encode()+c+common*5+b' = 7\n' for i,c in enumerate([b'A',b'B',b'\xff',b':',b'Z',b'\0']*8)]
edge=[b'package p\nvar ZZ'+b'k'*120+c+b'm'*74+b' = 7\n' for c in [b'9',b' ',b'\n',b'/',b'Z',b'#']*8]
full=[b'package p\n'+b'a'*1013+c for c in [b'\n',b'b',b' ',b'\xff',b' ',b' ',b'\n']]

ties=[b'package p\n'+b' '*110+(b'var '+bytes([65+i%24])+b'=0; ')*90+b'\n' for i in range(32)]
sparse=[b'package p\n'+b' '*110+(b'var '+bytes([65+i%24])+b'=0;')*90+b'\n' for i in range(32)]

noise=[s.replace(b'\n',b' ') for s in noise[:60]]
cuts=[b'package p\nvar a = '+bytes(rand.choice(b' .,(){}abcdefghijklmnopqrstuvwxyz') for _ in range(18))+b'\n' for i in range(100)]
missing=[b'package p\nfunc f(){return ('+bytes([a])+b'}\n' for a in b'1x2,4?5 7a9bc!d1']
identity=[b'package p\nvar v=1\n']*8
for name,docs in [('missing',missing),('identity',identity),('ties',ties),('sparse',sparse),('live',mix[:64]),('gray',gray),('letters',stems(992)),('random',rnd[:20]),('noise',noise),('cuts',cuts)]:
    panel(name,docs)
print(wallet)
