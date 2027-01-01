import sys,ast,subprocess,itertools,random
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'axes70'))
from slab import *
sys.path.insert(0,str(Path(__file__).parent.parent/'frontier71'))
from solver import *
D,S=sys.argv[1:]
cost=Counter()
def charge(**kw):
    cost.update(kw)
    assert cost['direct']+cost['shadow']<=3100 and cost['shadow']<=600 and cost["direct"]<=2500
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
def formula(z,x,y):
    i,j,rx,ry,label=z
    if label=='clean':return ('clean',0,0,0)
    line,tail=label.split(':',1)
    return tail,int(line)+rx*(x-i)+ry*(y-j),rx,ry
def relevant(cells,x,y):
    assert all(t is not None for _,t,_ in cells)
    for d,_,z in cells:
        tail,c,a,b=formula(z,0,0)
        for other,_,z2 in cells:
            cost['pairs']+=1
            tail2,c2,a2,b2=formula(z2,x,y)
            if tail==tail2 and (c,a,b)==(c2,a2,b2):continue
            out={}
            for (u,v),(l,h,s) in d.items():
                l2,h2,s2=other[u,v]
                w=u*x+v*y
                lo=max(l,l2-w)
                hi=min(h,h2-w)
                if lo>hi:break
                out[u,v]=lo,hi,s|{k-w for k in s2}
            else:
                if tail==tail2 and (a,b)!=(a2,b2):
                    out=add(out,(0,c-c2,a-a2,b-b2,False))
                p=solve(out)
                if p is not None:
                    i,j=p
                    assert lookup(cells,i,j)!=lookup(cells,i+x,j+y)
                    return p
from functools import cache
def dp(g,m,n):
    @cache
    def f(x,y,u,v):
        cost['states']+=1
        assert cost['states']<=200000
        if all(g[i,j]==g[x,y] for i in range(x,u+1) for j in range(y,v+1)):return 0,0
        options=[]
        if x<u:options.append((f(x+1,y,u,v),f(x,y,u-1,v)))
        if y<v:options.append((f(x,y+1,u,v),f(x,y,u,v-1)))
        return (1+min(max(a[0],b[0]) for a,b in options),
                (1<<((u-x)+(v-y)))+min(a[1]+b[1] for a,b in options))
    p,q=f(0,0,m,n)
    return p,q
def depth(g,m,n):
    dx=any(g[i,j]!=g[i-1,j] for i,j in g if i)
    dy=any(g[i,j]!=g[i,j-1] for i,j in g if j)
    if dx and dy:
        for i in range(m):
            for j in range(n):
                a,b,c,d=g[i,j],g[i+1,j],g[i,j+1],g[i+1,j+1]
                if (a!=b or c!=d) and (a!=c or b!=d):return m+n
        raise AssertionError
    return m*dx+n*dy
for mask in range(512):
    g={(x,y):(mask>>(3*x+y))&1 for x in range(3) for y in range(3)}
    assert dp(g,2,2)[0]==depth(g,2,2)
print('all two by two widths',dict(cost))
def case(i,a,b,c,m,n):
    cells=discover(a,b,c,m,n)
    if any(t is None for d,t,z in cells):
        print(i,'incomplete')
        return
    w=[relevant(cells,*step) for step in [(1,0),(0,1)]]
    theorem=sum(v for r,v in zip(w,(m,n)) if r is not None)
    points={(0,0),(m,n),(0,n),(m,0)}
    for step,p in zip([(1,0),(0,1)],w):
        if p is not None:
            points.add(p)
            points.add(tuple(a+b for a,b in zip(p,step)))
    if m<=6:points=set(itertools.product(range(m+1),range(n+1)))
    xs=[(rep(m,x),rep(n,y)) for x,y in sorted(points)]
    ss=[raw(a,b,c,*t) for t in xs]
    direct=[]
    for j in range(0,len(xs),160):
        p=subprocess.run([D],input=b''.join(f'{len(s)}\n'.encode()+s for s in ss[j:j+160]),capture_output=True,check=True)
        for row in p.stdout.decode().splitlines():
            starts,events,label=row.split('\t')
            charge(direct=1,messages=int(events))
            direct.append(label)
    g=dict(zip(sorted(points),direct,strict=True))
    for p,label in g.items():assert label==lookup(cells,*p)
    expected=None
    if m<=6:
        d,e=dp(g,m,n)
        assert d==depth(g,m,n)==theorem
        expected=e/(1<<(m+n))
    print(i,m,n,len(cells),w,theorem,expected)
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
