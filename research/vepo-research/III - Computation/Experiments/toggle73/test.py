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
def different(cells,m,n,transform):
    # Each coordinate has (sign, shift, maximum original count).
    (s,x,mx),(t,y,ny)=transform
    for d,_,z in cells:
        tail,c,a,b=formula(z,0,0)
        for other,_,z2 in cells:
            cost['pair']+=1
            tail2,c2,a2,b2=formula(z2,x,y)
            a2*=s
            b2*=t
            if tail==tail2 and (c,a,b)==(c2,a2,b2):continue
            out=blank(mx,ny)
            for (u,v),(l,h,holes) in d.items():
                lo,hi,_=out[u,v]
                out[u,v]=(max(l,lo),min(h,hi),holes)
            for (u,v),(l,h,holes) in other.items():
                w=u*x+v*y
                u*=s
                v*=t
                if (u or v)<0:
                    u,v=-u,-v
                    l,h=-h,-l
                    w=-w
                    holes={-a for a in holes}
                lo,hi,prev=out[u,v]
                lo=max(l-w,lo)
                hi=min(h-w,hi)
                if lo>hi:break
                out[u,v]=lo,hi,prev|{a-w for a in holes}
            else:
                if tail==tail2 and (a,b)!=(a2,b2):
                    out=add(out,(0,c-c2,a-a2,b-b2,False))
                p=solve(out)
                if p is not None:
                    i,j=p
                    assert lookup(cells,i,j)!=lookup(cells,s*i+x,t*j+y)
                    return True
    return False
class Codec:
    def __init__(self,m,n,diff):
        self.m=m
        self.n=n
        widths=[m,n]
        base=[(1,0,m),(1,0,n)]
        self.par=[]
        for i,w in enumerate(widths):
            tr=base.copy()
            tr[i]=(1,2,w-2)
            self.par.append(w==1 or not diff(tr))
        self.lens=[1 if p else w for w,p in zip(widths,self.par)]
        self.a,self.b=self.lens
        self.d=self.a+self.b
        self.relations=[]
        for z in range(1,4):
            tr=base.copy()
            mask=0
            for i,k in enumerate(self.lens):
                if z>>i&1:
                    tr[i]=(-1,k,k)
                    mask|=((1<<k)-1)<<(self.a if i else 0)
            if not diff(tr):self.relations.append(mask)
        basis={}
        for mask in self.relations:
            for j,b in sorted(basis.items(),reverse=True):
                if mask>>j&1:mask^=b
            if mask:basis[mask.bit_length()-1]=mask
        self.basis=sorted(basis.items(),reverse=True)
        self.indices=[i for i in range(self.d) if i not in basis]
        self.bits=len(self.indices)
        self.delta=[self.encode(1<<i) for i in range(m+n)]
    def encode(self,w):
        x=w&((1<<self.m)-1)
        y=w>>self.m
        if self.par[0]:x=x.bit_count()&1
        if self.par[1]:y=y.bit_count()&1
        v=x|(y<<self.a)
        for j,b in self.basis:
            if v>>j&1:v^=b
        return sum(((v>>i)&1)<<j for j,i in enumerate(self.indices))
    def point(self,state):
        v=sum(((state>>j)&1)<<i for j,i in enumerate(self.indices))
        return (v&((1<<self.a)-1)).bit_count(),(v>>self.a).bit_count()
    def update(self,state,index):
        return state^self.delta[index]
def weights(w,m):return (w&((1<<m)-1)).bit_count(),(w>>m).bit_count()
def exact(m,n,g):
    def diff(tr):
        (s,x,mx),(t,y,ny)=tr
        return any(g[i,j]!=g[s*i+x,t*j+y] for i in range(mx+1) for j in range(ny+1))
    co=Codec(m,n,diff)
    seq=list(range(1<<(m+n)))
    outputs=[g[weights(w,m)] for w in seq]
    periods={h for h in seq if all(outputs[w]==outputs[w^h] for w in seq)}
    assert {h for h in seq if co.encode(h)==0}==periods
    assert (1<<co.bits)*len(periods)==len(seq)
    for w in seq:
        state=co.encode(w)
        assert outputs[w]==g[co.point(state)]
        for i in range(m+n):
            assert co.update(state,i)==co.encode(w^(1<<i))
            charge(updates=1)
    return co.bits
for mask in range(512):
    g={(x,y):(mask>>(3*x+y))&1 for x in range(3) for y in range(3)}
    exact(2,2,g)
for m,n in [(2,2),(3,3),(4,4)]:
    for j,f in enumerate([lambda x,y:(x+y)%2,lambda x,y:x==y,lambda x,y:x==0 and y==0,lambda x,y:min(x,m-x),lambda x,y:(x%2,y%2)]):
        g={(x,y):f(x,y) for x in range(m+1) for y in range(n+1)}
        print('control',m,n,j,exact(m,n,g))
print('synthetic',dict(cost))
def case(i,a,b,c,m,n):
    cells=discover(a,b,c,m,n)
    if any(t is None for d,t,z in cells):
        print(i,'incomplete')
        return
    before=cost['pair']
    co=Codec(m,n,lambda tr:different(cells,m,n,tr))
    pairs=cost['pair']-before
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
    if m<=6:
        def diff(tr):
            (s,x,mx),(t,y,ny)=tr
            return any(g[i,j]!=g[s*i+x,t*j+y] for i in range(mx+1) for j in range(ny+1))
        check=Codec(m,n,diff)
        assert (co.par,co.basis)==(check.par,check.basis)
    state=word=0
    u=v=0
    for j in range(200+2*(m+n)):
        index=j%(m+n) if j<2*(m+n) else update_rng.randrange(m+n)
        sign=1-2*((word>>index)&1)
        if index<m:u+=sign
        else:v+=sign
        state=co.update(state,index)
        word^=1<<index
        assert 0<=state<1<<co.bits
        assert weights(word,m)==(u,v)
        assert lookup(cells,*co.point(state))==lookup(cells,u,v)
        charge(updates=1)
    print(i,m,n,len(cells),len(set(g.values())) if m<=6 else '-',co.par,len(co.basis),co.bits,((m+1)*(n+1)-1).bit_length(),pairs)
update_rng=random.Random(73261219)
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
