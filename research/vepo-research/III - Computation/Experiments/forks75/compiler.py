import sys,ast,subprocess,itertools,random
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'axes70'))
from slab import *
sys.path.insert(0,str(Path(__file__).parent.parent/'frontier71'))
from solver import *
S=sys.argv[3]
cost=Counter()
def charge(**kw):
    cost.update(kw)
    assert cost['direct']+cost['shadow']<=4000 and cost['shadow']<=60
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
    evidence.append((s.decode(),r.stdout.decode(),r.stderr.decode()))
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
a,b,c=b'package p\nfunc f( func x 1 for func /*',b'\n*/ {/*',b'\n*/ int .) {}\n\nfunc g() {}\n'
model=a+b'@'*6+b+b'@'*6+c
positions=[j for j,d in enumerate(model) if d==64]
evidence=[]
def compile_table():
    cells=discover(a,b,c,6,6)
    assert not any(t is None for d,t,z in cells)
    table={}
    for x in range(7):
        for y in range(7):
            answer=lookup(cells,x,y)
            assert table.setdefault(2*x+y,answer)==answer
    assert set(table)==set(range(19))
    return tuple(table[i] for i in range(19))

