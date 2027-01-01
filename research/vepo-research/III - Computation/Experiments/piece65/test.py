from pathlib import Path
from itertools import product
import subprocess,sys,ast,random,collections
here=Path(__file__).parent
D,S=sys.argv[1:3]
cost=collections.Counter()
def check():
    assert cost['direct']+cost['shadow']<=2300 and cost['shadow']<=500
    assert cost['messages']+cost['steps']<=2000000
def trace(a,b,x,force=0):
    s=a+x+b
    mask=b'0'*len(a)+b'1'*len(x)+b'0'*len(b)
    t=subprocess.run([S],input=f'{len(s)} 1 {force}\n'.encode()+s+mask,capture_output=True,check=True)
    h,label=t.stdout.decode().splitlines()[1].split('\t')
    flags,k,l,r,row,steps,ops,calls,tests,var,changed=map(int,h.split())
    cost.update(shadow=1,steps=steps,ops=ops,calls=calls,tests=tests,variable=var,shadow_bytes=len(s))
    check()
    assert k==x.count(10) and changed==int(bool(force))
    decisions=[]
    for line in t.stderr.decode().splitlines():
        n,kind,at,d,y,u,v=map(int,line.split()[1:])
        decisions.append((n,kind,at-d*k,d,y))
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
def predict(anchor,w):
    flags,k,l,r,row,label,_=anchor
    assert l<=w<=r and not flags
    if row:
        line,tail=label.split(':',1)
        label=str(int(line)+w-k)+':'+tail
    return label
def rep(m,k):return b'\n'*k+b' '*(m-k)
rng=random.Random(65261219)
def cover(i,a,b,m,xs,all_paths=False):
    before=cost.copy()
    results=direct(a,b,xs)
    k=0
    pieces=[]
    while k<=m and len(pieces)<12:
        rec=trace(a,b,rep(m,k))
        assert rec[5]==results[xs.index(rep(m,k))]
        if rec[0]:
            print('decline',i,k,rec[0])
            break
        assert k==rec[2]
        pieces.append(rec)
        k=rec[3]+1
    print('cover',i,m,[(p[2],p[3],p[4],p[5]) for p in pieces],sum(x.count(10)<k for x in xs),len(xs),dict(cost-before))
    for x,label in zip(xs,results,strict=True):
        w=x.count(10)
        if w>=k:continue
        p,=[p for p in pieces if p[2]<=w<=p[3]]
        assert predict(p,w)==label
        if all_paths:
            rec=trace(a,b,x)
            assert not rec[0] and rec[2:5]==p[2:5] and rec[5]==label and rec[-1]==p[-1]
    return pieces
a,b=b'package\nc f(){t: ,/*',b'\n*/]:}'
p=cover('minimum',a,b,4,[bytes(t) for t in product(b' \n',repeat=4)],True)
q=[trace(a,b,rep(4,k)) for k in (3,4)]
first=next((x,y) for x,y in zip(q[0][-1],q[1][-1]) if x!=y)
print('diverge',first)
assert first[0][:4]==first[1][:4]
for k in (3,4):
    alt=trace(a,b,rep(4,k),first[0][0])
    print('forced',k,alt[:6],alt[-1]==q[4-k][-1])
    assert alt[0]&1048576
print('minimum inclusive',dict(cost))
def sample(m):
    xs=[rep(m,k) for k in range(m+1)] if m<=80 else [rep(m,k) for k in (0,1,399,400,799,800)]
    for k in (1,2,m//3,m//2,m-2,m-1):
        for _ in range(2):xs.append(bytes(rng.sample(rep(m,k),m)))
    return list(dict.fromkeys(xs))
for i,line in enumerate((here.parent/'reversal64/examples.txt').read_text().splitlines()[:12]):
    (a,b,m),_,_=ast.literal_eval(line)
    cover(i,a+b'/*',b'\n*/'+b,m,sample(m))
cover('wide',b'package p\n/*',b'\n*/\nvar x = )\n',800,sample(800))
bad=trace(b'package p\n//',b'\nvar x = )\n',b'    ')
assert bad[0]
print('negative',bad[:6])
print('all inclusive',dict(cost))
