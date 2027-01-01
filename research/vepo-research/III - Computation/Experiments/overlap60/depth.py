from pathlib import Path
import subprocess,sys
here=Path(sys.argv[3])
prior=Path(__file__).resolve().parent.parent
s=(prior/'shadow57/test.py').read_text()
exec(s[s.index("p='package"):s.index('direct=[]')])
shadow=[]
direct=[]
def encoded(k):
    return ''.join('\n' if k>>i&1 else ' ' for i in range(3))
for depth in range(0,64):
    f=p+('/*@\n*/\n'+l)*3+l*depth+t
    mask=bytes(48+int(c=='@') for c in f)
    for k in range(8):
        chars=iter(encoded(k))
        b=''.join(next(chars) if c=='@' else c for c in f).encode()
        direct.append(encode(b))
        if k==5:shadow.append(encode(b)+mask)
assert len(direct)+len(shadow)+549+2<=1200
logs=invoke(sys.argv[1],b''.join(shadow))
plain=b''.join(invoke(sys.argv[2],b''.join(direct[i:i+200])) for i in range(0,len(direct),200))
(here/'extra-shadow.txt').write_bytes(logs)
(here/'extra-direct.txt').write_bytes(plain)
results=logs.decode().splitlines()[1:]
oracle=plain.decode().splitlines()
assert len(results)==64 and len(oracle)==512
checks=0
for d,row in enumerate(results):
    info,observed=row.split('\t')
    flags,steps,sums,diffs,fees,absolute,orig,bits=map(int,info.split())
    assert orig==5 and observed==oracle[8*d+5].split('\t')[2]
    if flags:print('refused',d,flags);continue
    assert bits==7
    for k in range(8):
        assert oracle[8*d+k].split('\t')[2]==shift(observed,k.bit_count()-2)
        checks+=1
print('checks',checks,'steps',sum(int(row.split()[1]) for row in results),'direct messages',sum(int(row.split('\t')[1]) for row in oracle))

