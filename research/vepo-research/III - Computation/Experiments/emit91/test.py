from pathlib import Path
from itertools import product,combinations_with_replacement
from collections import Counter,defaultdict
import random,re,json,hashlib
old=Path(__file__).parent.parent/'names86'
src=(old.parent/'splice87/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='b2d4169c7f4b2f2c77299d6f38f1121baea3b8c6169d208bf212aba99f675e29'
exec(src.decode().split('stats=')[0].replace("1024","1000000"))
cls=(old/'online.py').read_text()
exec(cls[cls.index('def classify'):cls.index('class Online')].replace('1024','1000000'))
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
    if not 1<=total<=1000000:return False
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

def periods(x):
    z=[0]*len(x)
    for i in range(1,len(x)):
        j=z[i-1]
        while j and x[j]!=x[i]:j=z[j-1]
        z[i]=j+int(x[j]==x[i])
    return len(x)-z[-1]
def ok(s,p):
    return s[:-p]==s[p:]
def parts(s):
    i=0
    while i<len(s):
        j=i+1
        if s[i] in WORD:
            while j<len(s) and s[j] in WORD:j+=1
        if s[i] in b'qf' and 2<=j-i<=63 and s[i:j]!=b'func':
            yield bytes((s[i],255))
            for _ in range(j-i-1):yield b''
        else:
            for k in range(i,j):yield s[k:k+1]
        i=j
def build(s,b,m):
    out=list(parts(s))
    pos=[0]
    for z in out:pos.append(pos[-1]+len(z))
    y=b''.join(out)
    assert y==encode(s,True)
    idx={}
    w=b
    while w<=len(s):
        flags=[]
        for i in range(0,len(s)-w+1,w):
            right=pos[i+w]+2*w
            f=False
            if right<=len(y):
                v=y[pos[i]:right]
                f=periods(v)<=w
                m['setup_window']+=len(v)
            flags.append(f)
        idx[w]=flags
        m['flags']+=len(flags)
        w*=2
    m['setup']+=len(s)
    return idx
def cross(n,region,L,H,R,index,b,m):
    def emit(a,z):
        if a==z:return b''
        i=max(0,a-63)
        raw=region(i,min(n,z+63))
        m['sampled']+=len(raw)
        return b''.join(list(parts(raw))[a-i:z-i])
    p=len(R)
    assert p>0
    w=b
    while w<p:w*=2
    m['w']+=w
    m['displaced']+=H-L
    # Check the initial partial block plus p outputs from the following region.
    h=min(H,(L+w-1)//w*w)
    front=bytearray(emit(L,h))
    need=len(front)+p
    j=h
    while len(front)<need and j<H:
        end=min(j+w,H)
        front.extend(emit(j,end))
        j=end
    if any(c!=R[t%p] for t,c in enumerate(front)):return None
    if j==H:return bytes((R+front)[-p:])
    # Find an aligned suffix of at least 2w outputs from the far end.
    tail=[]
    k=H
    size=0
    while size<2*w and k>h:
        start=max(h,((k-1)//w)*w)
        x=emit(start,k)
        tail.append(x)
        size+=len(x)
        k=start
    back=b''.join(reversed(tail))
    if back[p:]!=back[:-p]:return None
    if k==h and size<p:return bytes((R+front)[-p:])
    for t in range(k//w-1,h//w-1,-1):
        m['checks']+=1
        if not index[w][t]:return None
    return back[-p:]
def indexed(n,load,E,m,index,basis):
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
    if not 1<=total<=1000000:return False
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
                long,short=(A,B) if len(A)>len(B) else (B,A)
                if long[:len(short)]!=short:return False
                rest=bytes(long[len(short):])
                v=cross(n,region,start,l,rest,index,basis,m)
                if v is None:return False
                long[:]=v
                short.clear()
        A.extend(past[j])
        B.extend(values[j])
    
    return A==B
stats=defaultdict(Counter)
sig=hashlib.sha256()
def trial(g,s,b,Q):
    m=stats[g]
    index=build(s,b,m)
    assert sum(map(len,index.values()))<2*len(s)/b
    ks=classify(s)
    assert ks
    for E in Q:
        v=[]
        p=0
        for a,z,x in E:v.extend([s[p:a],x]);p=z
        t=b''.join((*v,s[p:]))
        kt=classify(t)
        truth=bool(kt and kt[0]==ks[0])
        local=Counter()
        seen=set()
        def load(i):
            assert 0<=i<len(s) and i not in seen
            seen.add(i)
            return s[i]
        got=indexed(len(s),load,E,local,index,b)
        assert got==truth,(s[:100],E,truth,got)
        z=Counter()
        assert sparse(len(s),s.__getitem__,E,z)==truth
        old=Counter()
        l=E[0][0]
        r=E[-1][1]
        assert decide(len(s),s.__getitem__,l,r,t[l:len(t)-(len(s)-r)],old)==truth
        assert len(seen)==local['old']
        m.update(local)
        m.update(queries=1,hits=int(got),full=len(t),noindex=z['old']+z['ins'],envelope=old['insert']+old['deleted']+old['context'])
        sig.update(repr((g,len(s),E,got,len(seen))).encode())
log=json.loads((old/'payload1.ledger').read_bytes())
files=list(dict.fromkeys(e['response']['result']['structuredContent']['content'].encode() for e in log[1:35]))
for batch in (files[:16],files[16:]):
    for s in batch:
        Q=[]
        for t in batch:
            sr=list(re.finditer(rb'\bq\w+',s))
            tr=list(re.finditer(rb'\bq\w+',t))
            Q.append([(a.start()+1,a.end(),d[0][1:]) for a,d in zip(sr,tr,strict=True)])
        trial('siblings',s,8,Q)
rng=random.Random(9105)
for size in (1,4,8,16,32):
    for phase in range(size):
        q=b'q'+b'_'*62+b' '
        s=b' '*phase+q*64+b'!'
        j=len(s)-1
        Q=[[(phase,phase,b'q2 '*r),(j-len(q)*r,j,b'')] for r in [1,2,4]]
        trial('markers',s,size,Q)
        bad=phase+64*35+63
        trial('defect',s[:bad]+b'.'+s[bad+1:],size,Q)
for n in [1,2,4,7,15,31,100,500,2500,10000,50000]:
    s=b'qq '+b' '*n+b' !'
    j=len(s)-2
    Q=[[(1,2,b'y '),(j,j+1,b'')],[(1,2,b'y.'),(j,j+1,b'')]]
    trial('literal',s,16,Q)
    trial('period',b'qq '+b'ab'*n+b' !',16,[[(3,3,b'ab'),(3+n*2-2,3+n*2,b'')]])
for i in range(40):
    s=b'qq '+bytes(rng.choices(b'qfAb9 _.\n',k=90))+b' '
    Q=[]
    for _ in range(100):
        a=sorted(rng.choices(range(len(s)+1),k=2*rng.randint(2,6)))
        Q.append([(u,v,rng.choice([b'q',b'',b'q'*63,b' ',b'func',b'q.',b'\0'])) for u,v in zip(a[::2],a[1::2])])
    trial('random',s,4,Q)
# Directly test crossing positions with either incoming sign by symmetry.
for z in range(3):
    s=b'qa '+(b'qq '*180 if z==0 else b' '+b'q'*63+b' '+b'.'*420 if z==1 else b' '*420)+b'!'
    m=stats['cross']
    idx=build(s,4,m)
    out=list(parts(s))
    for _ in range(800):
        a=rng.randrange(len(s))
        h=rng.randrange(a+1,len(s)+1)
        G=b''.join(out[a:h])
        p=rng.randrange(1,15)
        R=(G+b' '*p)[:p]
        if rng.randrange(3)==0:R=b'.'*p
        zed=cross(len(s),lambda x,y:s[x:y],a,h,R,idx,4,m)
        expected=(R+G)[-p:] if (R+G).startswith(G) else None
        assert zed==expected,(a,h,R,G[:20],zed,expected)
        m.update(queries=1,hits=int(zed is not None))
for g,m in stats.items():print(g,dict(m))
q=sum(m['queries'] for m in stats.values())
n=sum(m['setup'] for m in stats.values())
print(q,n,sig.hexdigest())
assert q<=160000 and n<=2000000
