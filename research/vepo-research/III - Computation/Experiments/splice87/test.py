from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
import random,re,json,hashlib
old=Path(__file__).parent.parent/'names86'
src=(old/'online.py').read_text()
exec(src[src.index('def classify'):src.index('class Online')])
WORD=set(b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')
def encode(s,last):
    out=bytearray()
    i=0
    while i<len(s):
        j=i+1
        if s[i] in WORD:
            while j<len(s) and s[j] in WORD:j+=1
        if s[i] in b'qf' and 2<=j-i<=63 and s[i:j]!=b'func':
            if last and j==len(s):return
            out.extend((s[i],255))
        else:out.extend(s[i:j])
        i=j
    return bytes(out)
def decide(n,read,a,b,add,m,cap=64):
    assert 0<=a<=b<=n
    m['insert']+=len(add)
    if not (1<=n-(b-a)+len(add)<=1024 and add.isascii() and b'\0' not in add):return False
    l=bytearray()
    r=bytearray()
    for i in range(a-1,max(-1,a-1-cap),-1):
        x=read(i)
        l.append(x)
        if x not in WORD:break
    l.reverse()
    for i in range(b,min(n,b+cap)):
        x=read(i)
        r.append(x)
        if x not in WORD:break
    m['context']+=len(l)+len(r)
    final=b+len(r)==n
    loc=encode(bytes(l)+add+bytes(r),final)
    m['encode']+=len(l)+len(r)+len(add)
    if loc is None:return False
    if 2*(len(l)+b-a+len(r))>63*len(loc):
        m['early']+=1
        return False
    m['deleted']+=b-a
    m['encode']+=len(l)+b-a+len(r)
    return loc==encode(bytes(l)+bytes(map(read,range(a,b)))+bytes(r),final)
stats=defaultdict(Counter)
sig=hashlib.sha256()
def test(g,s,a,b,v):
    m=stats[g]
    kw=classify(s)
    assert kw
    t=s[:a]+v+s[b:]
    nxt=classify(t)
    truth=bool(nxt and nxt[0]==kw[0])
    use=set()
    def rd(i):
        assert i not in use and max(0,a-64)<=i<min(len(s),b+64)
        use.add(i)
        return s[i]
    ok=decide(len(s),rd,a,b,v,m)
    assert ok==truth,(s,a,b,v,t,truth,ok)
    left=a
    right=b
    while left and s[left-1] in WORD:left-=1
    while right<len(s) and s[right] in WORD:right+=1
    m.update(n=1,hit=int(ok),new=len(t),raw=int(s[a:b]==v),reads=len(use),scan=right-left+int(left>0)+int(right<len(s)),removed=b-a)
    sig.update(repr((g,s,a,b,v,truth)).encode())
def compare(g,s,t):
    i=0
    while i<min(len(s),len(t)) and s[i]==t[i]:i+=1
    u,v=len(s),len(t)
    while u>i and v>i and s[u-1]==t[v-1]:u-=1;v-=1
    stats[g]['trim']+=2*(i+len(s)-u)+int(i<min(len(s),len(t)))*2+int(i<u and i<v)*2
    test(g,s,i,u,t[i:v])
log=json.loads((old/'payload1.ledger').read_bytes())
files=list(dict.fromkeys(e['response']['result']['structuredContent']['content'].encode() for e in log[1:35]))
assert len(files)==32
for s,t in product(files,repeat=2):compare('saved',s,t)
for k in range(6):
    for z in product(b'qA ',repeat=k):
        s=b'qa '+bytes(z)+b' '
        for a in range(len(s)+1):
            for b in range(a,len(s)+1):
                for v in [b'',b' ',b'q',b'A',b'fa',b'func',b'0_']:
                    test('exhaust',s,a,b,v)
rng=random.Random(8703)
for i in range(8000):
    s=b'qq '+b' '.join(rng.choice([b'q',b'f',b'func',b'Q',b'_'])+rng.choice([b'9',b'_',b'q'])*rng.choice([1,2,60,61,62,63,64,65,155]) for _ in range(5))+b' '
    a=rng.randrange(len(s)+1)
    b=min(len(s),a+rng.choice([0,1,2,62,63,64,rng.randrange(512)]))
    test('random',s,a,b,rng.choice([b' ',b'q',b'\0',b'\xff',b'',b'0',b'func',b'_f',b'q'*62,b'q'*64]))
for n in [1,2,61,62,63,64,65,126,127,128,255,512,998]:
    s=b'qq '+b'q'*n+b' '
    for a in range(3,len(s)):
        test('run',s,a,a+1,b'9')
        test('run',s,a,a,b'q')
        test('run',s,a,a+1,b'')
    test('remove',s,3,len(s)-1,b'')
for a in range(3,975,3):
    test('stable',b'qq '*330,a+1,a+2,b'X_8')
for s in (b'qq '+b'q'+b'a'*62+b' ',b'qq _'+b'q'+b'a'*62+b' '):
    test('sharp',s,len(s)-2,len(s)-1,b'z')
    print('boundary',len(s),classify(s)[0]==classify(s[:-2]+b'z ')[0])
for g,m in stats.items():
    print(g,dict(m))
    assert m['reads']==m['context']+m['deleted'] and m['context']<=128*m['n']
print(sum(m['n'] for m in stats.values()),sig.hexdigest())
assert sum(m['n'] for m in stats.values())<=300000
