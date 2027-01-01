from pathlib import Path
import sys,random,hashlib,subprocess
here=Path(__file__).resolve().parent
target=Path(sys.argv[3])
driver=(here.parent/'shadow57/test.py').read_text()
exec(driver[:driver.index('result=invoke')])
base_n=len(direct)
shadow_n=len(sample)
rng=random.Random(631219)
cases={
    'single':p+'/*'+'@'*800+'\n*/\n'+t,
    'hundred':p+('/*@\n*/\n'*100)+t,
    'deep':p+('/*'+'@'*25+'\n*/\n'+l)*9+l*34+t,
    'mid':p+'/*'+'@'*70+'\n*/\n'+t+'/*'+'@'*75+'\n*/\n',
    'edge':p+'/*'+'@'*65+'\n*/\n'+'func f(',
    'bad':p+'//'+'@'*200+'\n'+t,
    'two':p+'/*'+'@'*140+'\n*/\n'+l+'/*'+'@'*130+'\n*/\n'+t,
    'clean':p+('/*'+'@'*50+'\n*/\n'+l)*12,
}
prefix=[]
for name,f in cases.items():
    k=f.count('@')
    assert len(f)<1000 and k>64
    alt=sum(1<<j for j in range(0,k,2))
    choices=[alt,0,2**k-1,1,1<<63,1<<64,1<<(k-1)]+[rng.getrandbits(k) for _ in range(55)]
    def word(x):
        cursor=iter(range(k))
        return bytes((10 if x>>next(cursor)&1 else 32) if ch=='@' else ord(ch) for ch in f)
    prefix.append((name,len(sample),len(direct),k,choices))
    for x in choices[:3]:
        sample.append(encode(word(x))+bytes(48+int(c=='@') for c in f))
    direct.extend(encode(word(x)) for x in choices)
assert len(sample)+len(direct)<=1200
print('combined',len(sample),len(direct),flush=True)
r=(target/'shadow.txt').read_bytes() if len(sys.argv)>4 else invoke(sys.argv[1],b''.join(sample))
z=(target/'direct.txt').read_bytes() if len(sys.argv)>4 else b''.join(invoke(sys.argv[2],b''.join(direct[i:i+180])) for i in range(0,len(direct),180))
if len(sys.argv)==4:
    (target/'shadow.txt').write_bytes(r)
    (target/'direct.txt').write_bytes(z)
print('combined hashes',hashlib.sha256(r).hexdigest(),hashlib.sha256(z).hexdigest())
raw=r.decode().splitlines()[1:]
ctrl=z.decode().splitlines()
assert len(raw)==len(sample) and len(ctrl)==len(direct)
print('total steps',sum(int(row.split()[1]) for row in raw),'messages',sum(int(row.split('\t')[1]) for row in ctrl))
sample=sample[:shadow_n]
direct=direct[:base_n]
result=b'\n'.join(r.splitlines()[:shadow_n+1])+b'\n'
control=b'\n'.join(z.splitlines()[:base_n])+b'\n'
assert control==(Path(__file__).resolve().parent.parent/'overlap60/direct.txt').read_bytes()
exec(driver[driver.index('sizes,*lines='):],dict(globals()))
wide_checks=0
for name,i,j,k,choices in prefix:
    labels=[x.split('\t')[2] for x in ctrl[j:j+len(choices)]]
    for u in range(3):
        a,label=raw[i+u].split('\t')
        bad,n,_,_,_,_,w,span=map(int,a.split())
        begin,end=divmod(span,2**32)
        assert label==labels[u] and w==choices[u].bit_count()
        print(name,k,u,bad,n,begin,end,len(set(labels)),label)
        if bad:continue
        assert 0<=begin<=end<=k
        mask=(1<<end)-(1<<begin)
        for x,y in zip(choices,labels,strict=True):
            assert shift(label,(x&mask).bit_count()-(choices[u]&mask).bit_count())==y
            wide_checks+=1
print('wide comparisons',wide_checks)

