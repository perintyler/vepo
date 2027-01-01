from pathlib import Path
from itertools import product,combinations_with_replacement
from collections import Counter,defaultdict
import random,re,json,hashlib
old=Path(__file__).parent.parent/'names86'
src=(old.parent/'splice87/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='b2d4169c7f4b2f2c77299d6f38f1121baea3b8c6169d208bf212aba99f675e29'
exec(src.decode().split('stats=')[0])
def sparse(n,load,E,m):
    assert E
    total=n
    cut=0
    for a,b,s in E:
        assert cut<=a<=b<=n
        cut=b
        m['k']+=1
        m['ins']+=len(s)
        total+=len(s)-(b-a)
        if not s.isascii() or b'\0' in s:return False
    if not 1<=total<=1024:return False
    cache={}
    def byte(i):
        if i not in cache:
            cache[i]=load(i)
            m['old']+=1
        return cache[i]
    def region(i,j):return bytes(map(byte,range(i,j)))
    clusters=[]
    for j,(a,b,s) in enumerate(E):
        l=a
        r=b
        lo=E[j-1][1] if j else 0
        hi=E[j+1][0] if j+1<len(E) else n
        while l>max(lo,a-64):
            l-=1
            if byte(l) not in WORD:break
        while r<min(hi,b+64):
            r+=1
            if byte(r-1) not in WORD:break
        if clusters and clusters[-1][1]>=l:
            clusters[-1][1]=max(clusters[-1][1],r)
            clusters[-1][2].append((a,b,s))
        else:clusters.append([l,r,[(a,b,s)]])
    m['clusters']+=len(clusters)
    values=[]
    for l,r,edits in clusters:
        pieces=[]
        p=l
        for a,b,s in edits:
            pieces.extend((region(p,a),s))
            p=b
        pieces.append(region(p,r))
        x=b''.join(pieces)
        m['enc']+=len(x)
        y=encode(x,r==n)
        if y is None:return False
        values.append(y)
    if 2*sum(r-l for l,r,_ in clusters)>63*sum(map(len,values)):
        m['early']+=1
        return False
    past=[]
    for l,r,_ in clusters:
        m['enc']+=r-l
        past.append(encode(region(l,r),r==n))
    if sum(map(len,past))!=sum(map(len,values)):return False
    A=bytearray()
    B=bytearray()
    for j,(l,r,_) in enumerate(clusters):
        if j:
            start=clusters[j-1][1]
            if len(A)==len(B):
                if A!=B:return False
                A.clear()
                B.clear()
                m['canceled']+=l-start
            else:
                raw=region(start,l)
                pre=b'_'*64 if byte(start-1) in WORD else b''
                post=b'_'*64 if byte(l) in WORD else b''
                m['gap']+=len(raw)
                m['enc']+=len(pre)+len(raw)+len(post)
                z=encode(pre+raw+post,False)
                z=z[len(pre):len(z)-len(post)]
                A.extend(z)
                B.extend(z)
        A.extend(past[j])
        B.extend(values[j])
    if A==B and past!=values:m['rescued']+=1
    return A==B
stats=defaultdict(Counter)
sig=hashlib.sha256()
def test(g,s,E,target=None):
    m=stats[g]
    v=[]
    p=0
    for a,b,x in E:v.extend([s[p:a],x]);p=b
    t=b''.join((*v,s[p:]))
    assert target is None or t==target
    ks=classify(s)
    kt=classify(t)
    assert ks
    truth=bool(kt and kt[0]==ks[0])
    got=sparse(len(s),s.__getitem__,E,m)
    assert got==truth,(s,E,t,got,truth)
    l=E[0][0]
    r=E[-1][1]
    z=Counter()
    assert decide(len(s),s.__getitem__,l,r,t[l:len(t)-(len(s)-r)],z)==truth
    m.update(n=1,hit=int(got),full=len(t),envelope=z['insert']+z['deleted']+z['context'])
    sig.update(repr((g,s,E,truth)).encode())
log=json.loads((old/'payload1.ledger').read_bytes())
files=list(dict.fromkeys(e['response']['result']['structuredContent']['content'].encode() for e in log[1:35]))
for batch in (files[:16],files[16:]):
    for s,t in product(batch,repeat=2):
        sr=list(re.finditer(rb'\bq\w+',s))
        tr=list(re.finditer(rb'\bq\w+',t))
        test('siblings',s,[(a.start()+1,a.end(),b[0][1:]) for a,b in zip(sr,tr,strict=True)],t)
for k in range(4):
    for z in product(b'qA ',repeat=k):
        s=b'qa '+bytes(z)+b' '
        for a,b,c,d in combinations_with_replacement(range(len(s)+1),4):
            for x,y in product([b'',b'q',b' '],repeat=2):test('tiny',s,[(a,b,x),(c,d,y)])
rng=random.Random(8801)
for i in range(7000):
    s=b'qq '+b' '.join(rng.choice([b'q',b'f',b'func',b'Q',b'_'])+rng.choice([b'9',b'_',b'q'])*rng.choice([1,2,60,61,62,63,64,65,155]) for _ in range(5))+b' '
    p=sorted(rng.choices(range(len(s)+1),k=2*rng.randrange(2,6)))
    test('random',s,[(a,b,rng.choice([b'q',b'q'*63,b' ',b'',b'_f',b'func',b'q0 ',b'\xff'])) for a,b in zip(p[::2],p[1::2])])
for n in [1,2,63,64,65,129,250,500,990]:
    s=b'qx '+b' '*n+b' !'
    e=[(1,2,b'y '),(len(s)-2,len(s)-1,b'')]
    test('shift',s,e)
    for j in range(3,3+n):test('dot',s[:j]+b'.'+s[j+1:],e)
    t=b'qx '+b' '*n+b' qx '
    test('apart',t,[(1,2,b'y_1'),(len(t)-2,len(t)-1,b'Z')])
    s=b'qx '+b'q'*n+b' !'
    test('long',s,[(1,2,b'y '),(len(s)-2,len(s)-1,b'')])
    test('marker',b'qx '+b'qq '*min(n,300)+b'q_ !',[(1,2,b'z q1'),(3,6,b'')])
test('join',b'qq q f q ',[(4,5,b''),(6,7,b'')])
for g,m in stats.items():print(g,dict(m))
n=sum(m['n'] for m in stats.values())
print(n,sig.hexdigest())
assert n<=200000
