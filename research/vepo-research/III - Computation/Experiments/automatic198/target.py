import gzip,json,sys,subprocess,hashlib
from pathlib import Path
from collections import Counter
X=Path(__file__).parent
with gzip.open(X/('payload'+sys.argv[1]+'.json.gz')) as f:d=json.load(f)
root=Path(sys.argv[2])
assert hashlib.sha256((root/'probe').read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
samples=[s.encode() for s in d['entries'][:64]]
packet=b''.join(f'{len(s)} 1\n'.encode()+s for s in samples)
def run(force):
    return subprocess.check_output([root/'probe']+(['force'] if force else []),input=packet).decode().splitlines()
native,forced=run(False),run(True)
def parts(line):
    a,v,f,ans=line.split('\t')
    scans=[]
    events=[]
    for word in a.split():
        if word[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,word.split(','))
            scans.append((q,p,t,m,r,86 if q<165 and 86<=z<=89 else z,y,e))
        else:events.append(word)
    return scans,events,list(map(int,f.split(','))),ans
C=Counter()
by=Counter()
for i,(a,b) in enumerate(zip(native,forced,strict=True)):
    A,B=parts(a),parts(b)
    assert A[1]==B[1] and A[-1]==B[-1]
    h=B[2]
    allow=h[0]<4096 and not h[6] and not h[7]
    C.update(changed=int(a.split('\t')[0]!=b.split('\t')[0]),refused=int(not allow),events=len(A[1]),eligible=h[8],would_hit=h[9],origins=h[10])
    by[len(samples[i]),allow,B[-1]]+=1
    for z in d['history']:
        for k,j in z['result']['remember']['events']:
            if k!=i or j=='recipe':continue
            if j=='refuse':assert not allow;continue
            G=parts(forced[j])
            assert allow and G[:2]==B[:2] and G[2][:9]==B[2][:9] and G[-1]==B[-1]
            C['matched']+=1
print(C,by)

