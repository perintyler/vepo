from pathlib import Path
from itertools import product
import subprocess,sys,ast,random,collections
here=Path(__file__).parent
D,old,new=sys.argv[1:4]
cost=collections.Counter()
def check():
    assert cost['direct']+cost['shadow']<=2200 and cost['shadow']<=800
    assert cost['messages']+cost['steps']<=2000000
def trace(a,b,x,S,force=0):
    s=a+x+b
    mask=b'0'*len(a)+b'1'*len(x)+b'0'*len(b)
    t=subprocess.run([S],input=f'{len(s)} 0 {force}\n'.encode()+s+mask,capture_output=True,check=True)
    h,label=t.stdout.decode().splitlines()[1].split('\t')
    flags,k,l,r,row,steps,ops,calls,tests,var,changed=map(int,h.split())
    cost.update(shadow=1,steps=steps,ops=ops,calls=calls,tests=tests,variable=var,shadow_bytes=len(s))
    check()
    assert k==x.count(10) and changed==int(bool(force))
    if S==new:
        ns=list(map(int,t.stderr.decode().split()))
        assert len(ns)==6 and ns[2]<=16*ns[0]
        cost.update(dict(zip(['sites','skip','extra','local_fail','join','heads'],ns)))
    return flags,k,l,r,row,label,None
def direct(a,b,xs):
    ss=[a+x+b for x in xs]
    t=subprocess.run([D],input=b''.join(str(len(s)).encode()+b'\n'+s for s in ss),capture_output=True,check=True)
    out=[]
    for s,line in zip(ss,t.stdout.decode().splitlines(),strict=True):
        starts,events,label=line.split('\t')
        cost.update(direct=1,direct_bytes=len(s),starts=len(starts.split()),messages=int(events))
        check()
        out.append(label)
    return out
def predict(anchor,w):
    flags,k,l,r,row,label,_=anchor
    assert l<=w<=r and not flags
    if row:
        line,tail=label.split(':',1)
        label=str(int(line)+w-k)+':'+tail
    return label
def rep(m,k):return b'\n'*k+b' '*(m-k)
rng=random.Random(65261219)
def sample(m):
    xs=[rep(m,k) for k in range(m+1)] if m<=80 else [rep(m,k) for k in (0,1,399,400,799,800)]
    for k in (1,2,m//3,m//2,m-2,m-1):
        for _ in range(2):xs.append(bytes(rng.sample(rep(m,k),m)))
    return list(dict.fromkeys(xs))

totals=[collections.Counter(),collections.Counter()]
def cover(i,a,b,m,xs):
    results=direct(a,b,xs)
    anchors=[]
    for mode,S in enumerate([old,new]):
        before=cost.copy()
        k=0
        pieces=[]
        while k<=m and len(pieces)<64:
            rec=trace(a,b,rep(m,k),S)
            assert rec[5]==results[xs.index(rep(m,k))]
            if rec[0]:
                print('decline',i,mode,k,rec[0])
                break
            assert k==rec[2]
            pieces.append(rec)
            k=rec[3]+1
        for x,label in zip(xs,results,strict=True):
            w=x.count(10)
            if w>=k:continue
            p,=[p for p in pieces if p[2]<=w<=p[3]]
            assert predict(p,w)==label
        change=cost-before
        change.update(uncovered=sum(x.count(10)>=k for x in xs))
        totals[mode].update(change)
        print(i,mode,[p[3] for p in pieces],dict(change))
        anchors.append(pieces)
    for p in anchors[0]:
        k=p[1]
        v=next((x for x in anchors[1] if x[1]==k),None)
        if not v:v=trace(a,b,rep(m,k),new)
        assert not v[0] and v[2]<=p[2] and v[3]>=p[3] and v[4:6]==p[4:6],(i,p,v)
    if m<=80:
        for p in anchors[1]:
            if p[2]==p[3]:continue
            k=p[3]
            rec=trace(a,b,rep(m,k),new)
            assert not rec[0] and rec[2]<=p[2] and predict(p,k)==rec[5],(i,p,rec)
a,b=b'package\nc f(){t: ,/*',b'\n*/]:}'
cover('min',a,b,4,[bytes(t) for t in product(b' \n',repeat=4)])
for i,line in enumerate((here.parent/'reversal64/examples.txt').read_text().splitlines()[:12]):
    (a,b,m),_,_=ast.literal_eval(line)
    cover(i,a+b'/*',b'\n*/'+b,m,sample(m))
cover('wide',b'package p\n/*',b'\n*/\nvar x = )\n',800,sample(800))
bad=trace(b'package p\n//',b'\nvar x = )\n',b'    ',new)
assert bad[0]
print('negative',bad[:6])
print('all inclusive',dict(cost))
for t in totals:print(dict(t))
