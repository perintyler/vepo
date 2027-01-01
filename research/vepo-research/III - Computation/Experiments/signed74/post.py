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
    assert cost['updates']<=1000000
    assert cost['direct']+cost['shadow']<=1800 and cost['shadow']<=300 and cost["direct"]<=1500
    assert cost['steps']+cost['messages']<=2000000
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
def clique(adj):
    best=[]
    def visit(candidates,chosen):
        nonlocal best
        cost['nodes']+=1
        assert cost['nodes']<=3000000
        if len(chosen)>len(best):best=chosen
        if len(chosen)+candidates.bit_count()<=len(best):return
        # Color candidate subgraph greedily. Each clique meets a color at most once.
        order=[]
        k=0
        while candidates:
            k+=1
            free=candidates
            while free:
                bit=free&-free
                i=bit.bit_length()-1
                candidates^=bit
                free&=candidates&~adj[i]
                order.append((i,k))
        candidates=sum(1<<i for i,_ in order)
        for i,k in reversed(order):
            if len(chosen)+k<=len(best):return
            candidates^=1<<i
            visit(candidates&adj[i],chosen+[i])
    visit((1<<len(adj))-1,[])
    assert all(adj[i]>>j&1 for i in best for j in best if i!=j)
    return best
def key(shape,x,y):
    a,b,c=shape
    return (x-b*(y//c))%a,y%c
def quotient(g,forbid,start):
    for index in range(start,len(g)+1):
        for c in range(1,index+1):
            if index%c:continue
            a=index//c
            for b in range(a):
                cost['quotients']+=1
                if any(y%c==0 and (x-b*(y//c))%a==0 for x,y in forbid):continue
                return a,b,c
    raise AssertionError
def analyze(g):
    pts=sorted(g)
    forbid={(i-x,j-y) for x,y in pts for i,j in pts if g[x,y]!=g[i,j]}
    m=max(x for x,y in pts)
    n=max(y for x,y in pts)
    forbid={d for d in forbid if abs(d[0])<m or abs(d[1])<n}
    adj=[sum(1<<z for z,(i,j) in enumerate(pts) if (i-x,j-y) in forbid) for x,y in pts]
    forced=clique(adj)
    shape=quotient(g,sorted(forbid),len(forced))
    table={}
    states={key(shape,*p) for p in pts}
    for x,y in pts:
        u,v=key(shape,x,y)
        for r,s in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+r,y+s) in g:
                dst=key(shape,u+r,v+s)
                assert dst==key(shape,x+r,y+s) and table.setdefault((u,v,r,s),g[x+r,y+s])==g[x+r,y+s]
                charge(updates=1)
    assert len(forced)<=len(states)<=shape[0]*shape[2]
    return len(forced),len(states),shape
def kernel():
    hist=Counter()
    for mask in range(512):
        g={(x,y):(mask>>(3*x+y))&1 for x in range(3) for y in range(3)}
        lo,hi,shape=analyze(g)
        hist[lo,hi]+=1
        if lo<hi and hist[lo,hi]==1:print('gap',mask,lo,hi,shape)
    for n in range(1,9):
        for mask in range(1<<n):
            seq=[(mask>>i)&1 for i in range(n)]
            p=next(j for j in range(1,n+1) if j>=n-1 or seq[j:]==seq[:n-j])
            l,h,_=analyze({(i,0):v for i,v in enumerate(seq)})
            assert l==h==p
    print('synthetic',sorted(hist.items()),dict(cost))
kernel()
def case(i,a,b,c,m,n):
    cells=discover(a,b,c,m,n)
    if any(t is None for d,t,z in cells):
        print(i,'incomplete')
        return
    before=cost['pair']
    points={(0,0),(m,n),(0,n),(m,0)}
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
    l,h,shape=analyze(g)
    print('result',i,len(g),len(set(g.values())),l,h,shape)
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

