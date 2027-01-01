from pathlib import Path
from itertools import product
import subprocess,sys,ast,random,collections
here=Path(__file__).parent
D,S=sys.argv[1:3]
cost=collections.Counter()
def check():
    assert cost['direct']+cost['shadow']<=320 and cost['shadow']<=300 and cost["direct"]<=20
    assert cost['messages']+cost['steps']<=2000000
def trace(a,b,x,force=()):
    s=a+x+b
    mask=b'0'*len(a)+b'1'*len(x)+b'0'*len(b)
    t=subprocess.run([S],input=f'{len(s)} 1 {len(force)}{"".join(" "+str(j) for j in force)}\n'.encode()+s+mask,capture_output=True,check=True)
    h,label=t.stdout.decode().splitlines()[1].split('\t')
    flags,k,l,r,row,steps,ops,calls,tests,var,changed=map(int,h.split())
    cost.update(shadow=1,steps=steps,ops=ops,calls=calls,tests=tests,variable=var,shadow_bytes=len(s))
    check()
    assert k==x.count(10) and changed==len(force) and flags==1048576*bool(force)
    decisions=[]
    for line in t.stderr.decode().splitlines():
        n,kind,at,d,y,u,v=map(int,line.split()[1:])
        decisions.append((n,kind,at-d*k,d,y))
    assert [x[0] for x in decisions]==list(range(1,tests+1))
    if not flags:
        assert tests==len(decisions)
        def same(w):
            for n,kind,c,d,y in decisions:
                z=c+d*w
                if y!={0:z==0,-1:z<0,1:z<=0,2:z>0}[kind]:return False
            return True
        assert all(same(w) for w in range(l,r+1))
        assert not l or not same(l-1)
        assert r==len(x) or not same(r+1)
    return flags,k,l,r,row,label,decisions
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

a,b=b'package\nc f(){t: ,/*',b'\n*/]:}'
def rep(k):return b'\n'*k+b' '*(4-k)
labels=direct(a,b,[rep(k) for k in range(5)])
print(labels)
def search(k,j):
    found=[]
    order=[((),[])]
    for plan,prefix in order:
        assert cost['shadow']<300
        *_,label,seq=trace(a,b,rep(k),plan)
        assert seq[:len(prefix)]==prefix
        if not plan:assert label==labels[k]
        eligible=[(n,c,d,y) for n,kind,c,d,y in seq if kind==2 and ((c+d*j>0)!=y)]
        assert all(n in {e[0] for e in eligible} for n in plan)
        if label==labels[j]:found.append(plan)
        print(k,j,plan,eligible,len(seq),label,'ALL' if len(plan)==len(eligible) else '-')
        for n,c,d,y in eligible:
            if not plan or n>plan[-1]:
                order.append((plan+(n,),seq[:n]))
    print('summary',k,j,len(order),len(found),min(map(len,found),default=None),found[:5])
for k,j in [(3,4),(4,3),(2,3),(3,2)]:search(k,j)
print(dict(cost))
