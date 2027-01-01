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
names='size calls eligible bypass tests cmp fill copy evict hits hitbytes positions lf advance shadow fail docs blocksize reads writes apps avoided joins drops work resets'.split()
def panel(name,docs,chain=False):
    data=b''.join(f'{len(s)} {1+int(chain and i>0)}\n'.encode()+s for i,s in enumerate(docs))
    packet=bytearray()
    count=0
    for j,s in enumerate(docs):
        if not j or not chain:
            packet.extend(f'{len(s)} 1\n'.encode()+s)
        else:
            changes=[]
            a=docs[j-1]
            r=len(s)
            while r:
                if s[r-1]==a[r-1]:
                    r-=1
                    continue
                i=r-1
                while i and s[i-1]!=a[i-1]:i-=1
                changes.append(f'{i} {r}\n'.encode()+s[i:r])
                count+=r-i
                r=i
            packet.extend(f'{len(s)} 2\n{len(changes)}\n'.encode()+b''.join(changes))
    print('wire',name,int(chain),len(data),len(packet),count)
    extra='aux reg payload update lookup changes masks bad'.split()
    def run(opts=None,other=None):
        wallet['documents']+=len(docs)
        assert wallet['documents']<=14000
        cmd=[other or new]+(['force'] if False else [])
        out=subprocess.run(cmd,input=data if other else packet,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,env={} if opts is None else {x:'1' for x in opts})
        assert out.returncode==0,(name,opts,out.returncode,out.stderr[:500])
        P=out.stdout.split(b'\n')[:-1]
        assert len(P)==len(docs)
        tapes=[]
        work=0
        for line in P:
            a,n,c,t,b=line.split(b'\t')
            work+=int(n)
            tapes.append((a,c,t,b))
        wallet['visits']+=work
        assert wallet['visits']<=6000000
        return tapes,work,dict(zip(names if other else names+extra,map(int,out.stderr.split()),strict=True)) if opts!=None else {}
    T,V,_=run([])
    old=new.parent.parent/'chunk227-2'/'probe'
    assert hashlib.sha256(old.read_bytes()).hexdigest()=='a8f46cadacc4bc2fcf0b0438ffb83f393cb64ab6f8a659b9d3b096501ef86bb4'
    baseline=new.parent.parent/'span228-2'/'probe'
    assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='f90776537f5c84e7fb5a32ddea1694d926190292ee44bc74526e44aef6dae5a9'
    B,R,F=run(['JUMP','BLOCK'],baseline)
    assert T==B
    O,P,D=run(['JUMP','BLOCK'],old)
    assert T==O
    for opts in [['JUMP'],['JUMP','BLOCK','SHADOW'],['JUMP','BLOCK']]:
        S,U,M=run(opts)
        assert T==S,(name,opts,next(i for i,(a,b) in enumerate(zip(T,S)) if a!=b))
        if len(opts)==1:
            tiny=U;assert V-U==M['hits']+M['advance']
        elif 'SHADOW' in opts:
            assert V==U and M['shadow']==M['advance']+M['hits']
            seen=M
        else:
            assert V-U==M['advance']+M['hits']+M['avoided'] and tiny-U==M['avoided']
            if 'ONE' not in opts:assert seen==dict(M,shadow=V-tiny),(seen,M,V,tiny)
            assert R==U and M['payload']==count
            assert all(M[k]==F[k] for k in names if k!='reads')
            assert M['bad']==sum(x==0 or x>=128 for x in docs[-1])
            print(name,int(chain),tiny,V,P,D['reads'],U,F['reads'],M['reads'],M['apps'],*list(M.values())[-8:],flush=True)
    return [v[-2:] for v in T]
print('panel chain tiny prior chunk wordloads new prior_reads reads apps aux reg payload update lookup changes masks bad')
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
for name,docs in [('full',full),('switch',switch),('edge',edge)]+[(str(k),stems(k)) for k in [64,128,256,512,992]]+[('word',bulk),('random',rnd),('space',space),('comment',comment),('literal',literal),('live',mix[:64]),('gray',gray),('long',long),('lf',lf),('ineligible',bad),('noise',noise)]:
    assert len(set(map(len,docs)))==1
    reads=edits=prefix=0
    for a,b in zip(docs,docs[1:]):
        j=len(b)
        while j:
            reads+=1
            if a[j-1]==b[j-1]:j-=1;continue
            i=j
            while i:
                reads+=1
                if a[i-1]==b[i-1]:break
                i-=1
            prefix+=i+i+j+(j-i)
            edits+=1
            j=i
    print('edits',name,reads,edits,prefix)
    A=panel(name,docs)
    B=panel(name,docs,True)
    print('tree and issue differences',name,sum(a!=b for (a,_),(b,_) in zip(A,B)),sum(a!=b for (_,a),(_,b) in zip(A,B)),flush=True)
print(wallet)
