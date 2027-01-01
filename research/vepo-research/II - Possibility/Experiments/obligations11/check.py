import random,sys,zlib
from itertools import product
from source import *
from circuit import *
from math import log2

def sat(f,m):
    return all(any(active(v,m) for v in c) for c in f)

def gain(g,m):
    return sum(w for i,w in enumerate(g) if m>>i&1)

def small():
    rng=random.Random(1219)
    P=b'fn p() {\n'
    U=b'p();\n'
    A,B,C,D=[bytes([i,10]) for i in range(65,69)]
    cases=[(P+A+B+U+C+D,A+B+C+D+P),
           (P+U,U),(P+U,b'fn p() {\np();'),(P+P+U,U),
           (b'p(); p();\n',P+U),(b'fn p() fn p()\n',P+U)]
    pool=[P,U,A,B,C,D,b'fn p() { }\n',b'fn q() { p();\n',b'p(); q()\n',b'\n']
    def file():
        return b''.join(rng.choices(pool,k=rng.randint(1,10))).rstrip(b'\n' if rng.random()<.4 else b'\0')
    cases.extend((file(),file()) for _ in range(300))
    masks=failed=0
    for i,(a,b) in enumerate(cases):
        old={'f':a}
        new={'f':b}
        check=direct(old,new)
        blocks,g=make(old,new)
        f,_=discover(blocks)
        if i==0:
            print('ternary',f)
            assert len(g)==3 and not sat(f,1) and all(sat(f,m) for m in (5,3,0))
        out,ans=solve(f,g,Circuit())
        want=zero
        cond=defaultdict(lambda:zero)
        for m in range(1<<len(g)):
            masks+=1
            assert masks<=80000
            ok=check(assemble(blocks,m))
            assert ok==sat(f,m),(i,m,f)
            if not ok:
                failed+=1
                continue
            r=(1,gain(g,m),-m)
            want=plus(want,r)
            for x in range(1,len(g)+1):
                v=x if active(x,m) else -x
                cond[v]=plus(cond[v],r)
        assert want==out and all(cond[v]==val for v,val in ans.items())
    print('small cases masks rejected',len(cases),masks,failed)

def stress():
    for n in (12,32,64,96):
        rng=random.Random(8675309)
        triples=[rng.sample(range(1,n+1),3) for _ in range(n)]
        basis={}
        f=set()
        for row in triples:
            vector=sum(1<<(v-1) for v in row)
            while vector:
                k=vector.bit_length()
                if k not in basis:
                    basis[k]=vector
                    break
                vector^=basis[k]
            for values in product(range(2),repeat=3):
                if sum(values)%2:
                    f.add(tuple(sorted(-x if b else x for x,b in zip(row,values))))
        f=tuple(sorted(f))
        expected=1<<(n-len(basis))
        if n==12:
            assert sum(sat(f,m) for m in range(1<<n))==expected
        c=Circuit()
        try:
            out,_=solve(f,[0]*n,c)
            assert out==(expected,0,0)
            status='ok'
        except Limit as e:
            status=str(e)
        print('wide',n,len(f),expected,status,len(c.nodes),dict(c.work),flush=True)
        if status!='ok': break

def experiment(root,folder,a,b,whole):
    idx=json.loads(Path('sources.json').read_text())
    old,new=[fetch(idx,root,pins[i]) for i in (a,b)]
    blocks,g=make(old,new,whole)
    f,d=discover(blocks)
    c=Circuit()
    out,ans=solve(f,g,c)
    n=len(g)
    full=(1<<n)-1
    assert assemble(blocks,0)=={p:x for p,x in old.items() if x}
    assert assemble(blocks,full)=={p:x for p,x in new.items() if x}
    check=direct(old,new)
    checks=0
    def verify(m):
        nonlocal checks
        assert checks+len(f)<=20000000
        checks+=len(f)
        return sat(f,m)
    win=-out[2]
    for m in (0,full,win,full//3):
        files=assemble(blocks,m)
        assert check(files)==verify(m)
        if m in (0,full,win):
            assert check(files)
        if m==win:
            witness={p:hashlib.sha256(buf).hexdigest() for p,buf in files.items()}
            assert out[1]==gain(g,m)
            nonblank=lambda fs:sum(bool(l.strip()) for source in fs.values() for l in lines(source))
            assert nonblank(files)-nonblank(old)==out[1]
    for v,(number,value,neg) in ans.items():
        assert number>0 and 0<=-neg<=full and active(v,-neg)
        assert verify(-neg) and gain(g,-neg)==value
    result={'pair':[a,b],'whole':whole,'cnf':f,'gains':g,'opt':out,'answers':ans,'selected_files':witness,
            'analysis':d,'work':c.work,'components':sorted([len(support(h)) for h in split(f)],reverse=True)}
    code=f'{a}{b}'+('file' if whole else 'hunk')
    payload=json.dumps(result,sort_keys=True,separators=(',',':')).encode()
    (Path(folder)/(code+'.z')).write_bytes(zlib.compress(payload))
    print(code,len(g),len(support(f)),len(f),max(result['components']),len(c.nodes),round(log2(out[0]),4),
          out[1],win.bit_count(),sum(x>0 for x in g),sum(x<0 for x in g),
          sum(z[1]<out[1] for z in ans.values()),len(ans),checks,hashlib.sha256(payload).hexdigest(),dict(c.work),flush=True)

if __name__=='__main__':
    small()
    stress()
    for a,b in ((0,2),(1,2),(2,3)):
        for whole in (False,True):
            experiment(sys.argv[1],sys.argv[2],a,b,whole)
