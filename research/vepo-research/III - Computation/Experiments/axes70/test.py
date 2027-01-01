import sys,ast,subprocess,itertools,random
from collections import Counter
from pathlib import Path
from slab import *
D,S=sys.argv[1:]
cost=Counter()
def charge(**kw):
    cost.update(kw)
    assert cost['direct']+cost['shadow']<=4000 and cost['shadow']<=700
    assert cost['steps']+cost['messages']<=3000000
def raw(a,b,c,left,right):return a+left+b+right+c
def probe(a,b,c,left,right):
    s=raw(a,b,c,left,right)
    mark=raw(b'0'*len(a),b'0'*len(b),b'0'*len(c),b'1'*len(left),b'1'*len(right))
    r=subprocess.run([S],input=f'{len(s)}\n'.encode()+s+mark,capture_output=True,check=True)
    h,label=r.stdout.decode().splitlines()[1].split('\t')
    flags,x,y,rx,ry,steps,ops,tests,var=map(int,h.split())
    charge(shadow=1,steps=steps,ops=ops,tests=tests,var=var)
    assert (x,y)==(left.count(10),right.count(10))
    trace=[tuple(map(int,row.split())) for row in r.stderr.decode().splitlines()]
    assert len(trace)==var
    return flags,x,y,rx,ry,trace,label
def location(s,label):
    if label=='clean':return None
    line,col,msg=label.split(':',2)
    return ([0]+[i+1 for i,x in enumerate(s) if x==10])[int(line)-1]+int(col)-1,msg
def vectors(m,n):
    if m+n<=6:
        return [(bytes(t[:m]),bytes(t[m:])) for t in itertools.product(b' \n',repeat=m+n)]
    def perm(k,w,shuffle):
        p=b'\n'*k+b' '*(w-k)
        return bytes(rng.sample(p,len(p))) if shuffle else p
    return list(dict.fromkeys((perm(x,m,t),perm(y,n,t)) for t in (0,1) for x in range(m+1) for y in range(n+1)))
def case(i,a,b,c,m,n):
    before=cost.copy()
    xs=vectors(m,n)
    ss=[raw(a,b,c,*t) for t in xs]
    direct=[]
    for j in range(0,len(xs),160):
        p=subprocess.run([D],input=b''.join(f'{len(s)}\n'.encode()+s for s in ss[j:j+160]),capture_output=True,check=True)
        for row in p.stdout.decode().splitlines():
            starts,events,label=row.split('\t')
            charge(direct=1,messages=int(events))
            direct.append(label)
    pts={}
    ref={}
    for pair,s,label in zip(xs,ss,direct,strict=True):
        w=tuple(v.count(10) for v in pair)
        assert pts.setdefault(w,location(s,label))==location(s,label)
        ref.setdefault(w,(pair,label))
    assert len(pts)==(m+1)*(n+1)
    dx=any(pts[x,y]!=pts[x-1,y] for x,y in pts if x)
    dy=any(pts[x,y]!=pts[x,y-1] for x,y in pts if y)
    nz=next(((x,y) for x,y in pts if x and y<n and pts[x,y]!=pts[x-1,y+1]),None)
    remaining=set(pts)
    outputs={}
    seen=set()
    fail=None
    while remaining:
        w=min(remaining)
        pair,label=ref[w]
        flags,x,y,rx,ry,trace,obs=probe(a,b,c,*pair)
        assert obs==label
        if flags:
            fail=(w,flags)
            break
        cell=compress(trace,m,n)
        seen.update(cell)
        charge(slabs=len(cell),holes=sum(len(z[2]) for z in cell.values()))
        for u,v in pts:
            ok=inside(cell,u,v)
            assert ok==all(holds(t,u,v) for t in trace)
            charge(validation=len(cell),raw_upper=len(trace))
            if not ok:continue
            assert (u,v) in remaining
            remaining.remove((u,v))
            result=obs
            if obs!='clean':
                line,tail=obs.split(':',1)
                result=str(int(line)+rx*(u-x)+ry*(v-y))+':'+tail
            outputs[u,v]=result
        assert w in outputs
    for (l,r),label in zip(xs,direct):
        w=l.count(10),r.count(10)
        if w in outputs:
            charge(covered=1)
            assert outputs[w]==label
        else:charge(fallback=1)
    d=cost-before
    print('case',i,m,n,len(xs),len(pts),d['shadow'],d['covered'],fail,len(set(pts.values())),int(dx),int(dy),nz,sorted(seen),d['holes'],d['var'],d['slabs'])
    if nz and dx and dy:
        x,y=nz
        print('witness',i,(a,b,c),nz,pts[x,y],pts[x-1,y+1],ref[x,y],ref[x-1,y+1])
    return dx,dy,nz
rng=random.Random(70261219)
unit()
ctx=[(b'package\nc f(){t: ,',b']:}')]
for row in (Path(__file__).parent.parent/'reversal64/examples.txt').read_text().splitlines()[:24]:
    (p,q,w),_,_=ast.literal_eval(row)
    if (p,q) not in ctx:ctx.append((p,q))
for i,(p,q) in enumerate(ctx[:6]):
    case('a'+str(i),p+b'/*',b'\n*//*',b'\n*/'+q,3,3)
for i,(p,q) in enumerate(ctx[:14]):
    j=p.rstrip().rfind(b' ')
    if j<9:j=len(p)-2
    case('b'+str(i),p[:j]+b'/*',b'\n*/'+p[j:]+b'/*',b'\n*/'+q,6,6)
for i,(p,q) in enumerate(ctx[:9]):
    j=q.find(b' ',2)
    if j<0:j=1
    case('c'+str(i),p+b'/*',b'\n*/'+q[:j]+b'/*',b'\n*/'+q[j:],6,6)
bad=probe(b'package p\n//',b'\n/*',b'\n*/\nvar x = )\n',b'  ',b'   ')
assert bad[0]
print('negative',bad[0])
print('totals',dict(cost))
