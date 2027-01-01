import sys,ast,subprocess,itertools,random
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'axes70'))
from slab import *
from solver import *
D,S=sys.argv[1:]
cost=Counter()
def charge(**kw):
    cost.update(kw)
    assert cost['direct']+cost['shadow']<=4000 and cost['shadow']<=800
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
def kernel():
    rng=random.Random(71261219)
    for _ in range(2500):
        m,n=rng.randrange(1,13),rng.randrange(1,13)
        x,y=rng.randrange(m+1),rng.randrange(n+1)
        d=blank(m,n)
        trace=[]
        for j in range(rng.randrange(1,18)):
            u,v=rng.choice(sorted(normals))
            k=rng.choice([-60,-1,1,30])
            op=rng.choice([-1,0,0,1,2])
            t=(op,-k*(u*x+v*y)+rng.randrange(-3,4),k*u,k*v,1)
            t=t[:-1]+(int(holds(t,x,y)),)
            if rng.randrange(8)==0:t=t[:-1]+(1-t[-1],)
            d=add(d,t)
            trace.append(t)
            if d is None:break
        result=solve(d)
        good={(i,j) for i in range(m+1) for j in range(n+1) if all(holds(t,i,j) for t in trace)}
        assert (result in good if good else result is None)
    print('random',dict(work))
    for n in (4,16,64,256):
        before=work.copy()
        d=blank(n,n)
        for j in range(2*n):d=add(d,(0,-j,1,1,0))
        assert solve(d)==(n,n)
        print('holes',n,dict(work-before))
def rep(m,x):return b'\n'*x+b' '*(m-x)
def discover(a,b,c,m,n):
    todo=[((0,0),(),blank(m,n))]
    cells=[]
    while todo:
        (x,y),prefix,domain=todo.pop()
        bad,i,j,rx,ry,trace,label=probe(a,b,c,rep(m,x),rep(n,y))
        if bad:
            cells.append((domain,None,(x,y,bad)))
            continue
        assert tuple(trace[:len(prefix)])==prefix
        for r in range(len(prefix),len(trace)):
            t=trace[r]
            alt=t[:-1]+(1-t[-1],)
            d=add(domain,alt)
            w=solve(d)
            if w is not None:
                todo.append((w,tuple(trace[:r])+(alt,),d))
            domain=add(domain,t)
            assert domain is not None
        assert inside(domain,x,y)
        cells.append((domain,trace,(x,y,rx,ry,label)))
    return cells
def lookup(cells,x,y):
    found=[]
    for d,trace,z in cells:
        hit=inside(d,x,y)
        if trace is not None:
            assert hit==all(holds(t,x,y) for t in trace)
        if hit:found.append((trace,z))
    assert len(found)==1
    trace,z=found[0]
    if trace is None:return
    i,j,rx,ry,label=z
    if label=='clean':return label
    l,tail=label.split(':',1)
    return str(int(l)+rx*(x-i)+ry*(y-j))+':'+tail
def grid(cells,m,n):
    # Free discovery of a new cell on a cache miss. Count the tests on earlier cells.
    if any(t is None for d,t,z in cells):return None
    known=[]
    tests=projections=0
    certs=[compress(t,m,n) for d,t,z in cells]
    for x in range(m+1):
        for y in range(n+1):
            for d in known:
                tests+=1
                for (a,b),(l,h,s) in d.items():
                    w=a*x+b*y
                    projections+=1
                    if w<l or w>h or w in s:break
                else:break
            else:
                d,=[d for d in certs if inside(d,x,y)]
                known.append(d)
    assert len(known)==len(certs)
    return tests,projections
def case(i,a,b,c,m,n):
    before=cost.copy()
    start=work.copy()
    cells=discover(a,b,c,m,n)
    refused=sum(t is None for d,t,z in cells)
    if m<=6:xs=vectors(m,n)
    else:
        xs=[(rep(m,x),rep(n,y)) for x,y in [(0,0),(0,n),(m,0),(m,n),(1,3),(m//2,n//2)]]
        for _ in range(34):
            xs.append((bytes(rng.choices([10,32],k=m)),bytes(rng.choices([10,32],k=n))))
    ss=[raw(a,b,c,*t) for t in xs]
    direct=[]
    for j in range(0,len(xs),160):
        p=subprocess.run([D],input=b''.join(f'{len(s)}\n'.encode()+s for s in ss[j:j+160]),capture_output=True,check=True)
        for row in p.stdout.decode().splitlines():
            starts,events,label=row.split('\t')
            charge(direct=1,messages=int(events))
            direct.append(label)
    for (left,right),label in zip(xs,direct,strict=True):
        got=lookup(cells,left.count(10),right.count(10))
        if got is None:charge(unresolved=1)
        else:
            assert got==label
            charge(covered=1)
    g=grid(cells,m,n)
    if g:charge(cached=g[0],direction=g[1])
    delta=work-start
    print(i,m,n,len(xs),len(cells),refused,(cost-before)['unresolved'],delta['solver'],delta['parity'],delta['pair'],g)
kernel()
start=work.copy()
rng=random.Random(70261219)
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
print('small',dict(work-start),dict(cost))
p,q=ctx[0]
for m,n in [(40,50),(160,180),(420,460)]:
    case('adj',p+b'/*',b'\n*//*',b'\n*/'+q,m,n)
    case('sep',b'package\nc f(){t:/*',b'\n*/ ,/*',b'\n*/]:}',m,n)
    case('stable',b'package p\n/*',b'\n*/\nvar a int\n/*',b'\n*/\nvar x = )\n',m,n)
print('total',dict(work-start),dict(cost))
