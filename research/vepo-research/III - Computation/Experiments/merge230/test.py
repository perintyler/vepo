import subprocess,sys,os,gzip,json,random,hashlib
from pathlib import Path
from collections import Counter
print(sys.version,flush=True)
new=Path(sys.argv[1])
assert hashlib.sha256(new.read_bytes()).hexdigest()=="25f5fc799b15830e00738252328a5c65af91f25db6cf72c446b259b45db8f6e3"
from alg import *
import zlib
here=Path(__file__).parent
with gzip.open(here.parent/'split206'/'raw1.json.gz') as f:rows=json.load(f)
with gzip.open(here.parent/'leaf215'/'payload1.json.gz') as f:live=json.load(f)
assert live['entries'][:64]==rows['samples'][:64]
mix=[s.encode() for s in rows['samples']]
wallet=Counter()
names='size calls eligible bypass tests cmp fill copy evict hits hitbytes positions lf advance shadow fail docs blocksize reads writes apps avoided joins drops work resets'.split()

print('name mode wire zipstream resets edits changed visits nodeDiff issueDiff masks hits')
def panel(name,docs):
    for mode in ('full','runs','cap','merge','strict','best'):
        packets=[]
        reset=edit=changed=0
        for i,s in enumerate(docs):
            z,b,q,r=choice(docs[i-1] if i else None,s,mode)
            packets.append(z)
            reset+=b
            edit+=q
            changed+=r
        data=b''.join(packets)
        obj=zlib.compressobj(9)
        zipped=b''.join(obj.compress(a)+obj.flush(zlib.Z_SYNC_FLUSH) for a in packets)+obj.flush()
        assert zlib.decompress(zipped)==data
        NN=None
        for shadow in (False,True):
            wallet['docs']+=len(docs)
            assert wallet['docs']<=15000
            t=subprocess.run([new],input=data,capture_output=True,env=dict(JUMP='1',BLOCK='1',**({'SHADOW':'1'} if shadow else {})),timeout=20)
            assert t.returncode==0,t.stderr[:500]
            Q=[l.split(b'\t') for l in t.stdout.split(b'\n')[:-1]]
            assert len(Q)==len(docs)
            V=sum(int(v[1]) for v in Q)
            wallet['visits']+=V
            assert wallet['visits']<7000000
            T=[(v[0],*v[2:]) for v in Q]
            if not shadow:
                NN=T
                risk=[v[-2:] for v in Q]
                if mode=='full':base=risk
                n=sum(x[0]!=y[0] for x,y in zip(base,risk))
                f=sum(x[1]!=y[1] for x,y in zip(base,risk))
                counts=dict(zip(names+'aux reg payload update lookup changes masks bad'.split(),map(int,t.stderr.split()),strict=True))
                print(name,mode,len(data),len(zipped),reset,edit,changed,V,n,f,counts['masks'],counts['hits'],flush=True)
            else:assert NN==T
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
for name,docs in [('ties',ties),('sparse',sparse),('live',mix[:64]),('lf',lf),('random',rnd),('noise',noise),('edge',edge),('switch',switch),('full',full),('letters',stems(992))]:
    assert len(set(map(len,docs)))==1
    panel(name,docs)
print(wallet)
