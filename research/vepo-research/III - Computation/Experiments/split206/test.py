import gzip,json,sys,subprocess,hashlib,random,itertools
from pathlib import Path
from collections import Counter,defaultdict
root=Path(sys.argv[1])
tag=sys.argv[2]
X=Path(__file__).resolve().parent
sys.argv=['adaptive','','','','',str(root)]
import adaptive as ad
def fixtures():
    for w in itertools.product(['123','"x"'],['123',')=('],*([['123','10i']]*4)):
        yield ('package p\n'+''.join(f'var A{i} = a[{x}](x)\n' for i,x in enumerate(w))).encode()
panel=list(fixtures())
random.Random(206).shuffle(panel)
with gzip.open(X.parent/'schedule201'/'payload1.json.gz') as f:contrast=[s.encode() for s in json.load(f)['entries'][:64]]
samples=panel+contrast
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

with gzip.open(X/('raw'+tag+'.json.gz'),'xt') as f:
    json.dump(dict(samples=[s.decode() for s in samples],native=native,forced=forced),f)
A=[parts(v) for v in native]
F=[parts(v) for v in forced]
assert len(A)==len(F)==len(samples)==128
def allow(i):
    f=F[i][2]
    return f[0]<4096 and not f[6] and not f[7]
print('status',Counter((len(s),allow(i),F[i][-1]) for i,s in enumerate(samples)))
print('pair controls',Counter((A[i][1]==F[i][1],A[i][-1]==F[i][-1]) for i in range(len(samples))))
assert all(A[i][1]==F[i][1] and A[i][-1]==F[i][-1] for i in range(len(samples)) if allow(i))
def classify(i,j):
    for k,old in enumerate(F[i][0]):
        q,p,*_=old
        t,m,r,z,y,e=ad.walk(samples[j],q,p,[])
        actual=(q,p,t,m,r,ad.canon[z] if q<165 else z,y,e)
        if old!=actual:return k,actual
    return None
def audit(ids):
    allowed=[i for i in ids if allow(i)]
    if not allowed:return
    K=len({tuple(F[i][0]) for i in allowed})
    blocks,words=ad.discover([samples[i] for i in ids])
    ad.phase='compiler'
    C=Counter()
    guards={}
    for i in allowed:
        guards[i]=ad.compile_guard(F[i][0],blocks,C,True)
    ad.phase='walk'
    counter=Counter()
    for i in allowed:
        nodes,entry=guards[i]
        for j,word in zip(ids,words):
            u=entry
            while u>1:
                b,children=nodes[u]
                u=children[word[b]]
            v=classify(i,j)
            assert bool(u)==(v is None)
            assert allow(j) or not u
            if not allow(j):continue
            correct=next(((k,b) for k,(a,b) in enumerate(zip(F[i][0],F[j][0])) if a!=b),None)
            assert v==correct,(i,j,v,correct)
            if v is None:
                assert F[i][0]==F[j][0] and F[i][1]==F[j][1] and F[i][3]==F[j][3]
                assert F[i][2][:9]==F[j][2][:9]
            counter['match' if not v else 'split']+=1
    ad.phase='schedule'
    start=ad.work['schedule']
    rng=random.Random(206)
    groups=[allowed]
    levels=[]
    while groups:
        parts=[]
        reps=[]
        for G in groups:
            pivot=rng.choice(G)
            reps.append(pivot)
            sub=defaultdict(list)
            for j in G:
                v=classify(pivot,j)
                if v is not None:sub[v].append(j)
            parts.extend(sub.values())
        levels.append(reps)
        groups=parts
    assert sum(map(len,levels))==K
    print('bin',len(samples[ids[0]]),len(ids),K,counter,levels,ad.work['schedule']-start,C)
audit(list(range(64)))
bins=defaultdict(list)
for i in range(64,128):
    s=samples[i]
    bins[len(s),tuple(j for j,c in enumerate(s) if c==10)].append(i)
for v in bins.values():audit(v)
print('all',ad.work)
