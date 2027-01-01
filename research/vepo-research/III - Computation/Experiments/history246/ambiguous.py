import sys,random,hashlib,subprocess
from pathlib import Path
from collections import Counter
P=Path(sys.argv[1])
assert hashlib.sha256(P.read_bytes()).hexdigest()=='28bdd4fc4a1caef9ffaf4fc1d65a87f9561e9a7e0b10586b088b6c8be93bd4ac'
print(sys.version)
wallet=Counter()
def fresh(s):return f'{len(s)} 1\n'.encode()+s
def change(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    t=0
    while i+t<min(len(a),len(b)) and a[-t-1]==b[-t-1]:t+=1
    j=len(a)-t
    z=b[i:len(b)-t]
    assert a[:i]+z+a[j:]==b
    return i,j,z
def edit(a,b,whole=False):
    i,j,z=(0,len(a),b) if whole else change(a,b)
    body=b'0\n' if a==b else f'1\n{i} {j} {len(z)}\n'.encode()
    return f'{len(b)} 2\n'.encode()+body+b
def launch(packet,n,flags=()):
    wallet['docs']+=n
    assert wallet['docs']<=18000
    p=subprocess.run([P],capture_output=True,input=packet,env={k:'1' for k in flags},timeout=30)
    assert p.returncode==0,(p.returncode,p.stdout.count(b'\n'),p.stderr[:180])
    out=[r.split(b'\t') for r in p.stdout.split(b'\n')[:-1]]
    assert len(out)==n
    m=list(map(int,p.stderr.split()[:32]))
    wallet['child']+=m[1]+m[16]+m[17]+m[25]+m[27]
    wallet['visits']+=sum(int(r[1]) for r in out)
    assert wallet['child']<=20000000 and wallet['visits']<=12000000
    return out
def test(cases):
    for t in range(0,len(cases),240):
        batch=cases[t:t+240]
        packet=b''.join(fresh(a)+edit(a,b)+fresh(b) for a,b in batch)
        out=launch(packet,3*len(batch))
        for idx,(a,b) in enumerate(batch):
            old,inc,new=out[3*idx:3*idx+3]
            wallet['reuse']+=inc[0].count(b'U')
            wallet['err']+=new[-1]!=b'clean'
            wallet['same']+=a==b
            wallet['fixed']+=old[-1]!=b'clean' and new[-1]==b'clean'
            for key,diag in [('node',-2),('issue',-1)]:
                if inc[diag]!=new[diag]:
                    wallet[key]+=1
                    if wallet[key]<=5:
                        print(key,t+idx,a,b,change(a,b),inc[-1],new[-1],flush=True)
    print(wallet,flush=True)
rng=random.Random(24602)
def instances():
    prefix=[b'package p\nfunc f(){',b'func f(){if ',b'func f(){for ',b'var x=',b'func f(){go ',b'type V ',b'func f(){switch ',b'func f(){defer ',b'func f(){return ',b'']
    mids=[b'f[T]',b'T[int,any]',b'X[a:b:c]',b'X.Y',b'struct{f int}',b'map[A]B',b'[]T',b'([x])',b'F(A)',b'S[T]{x}',b'*p.x',b'(*T)',b'func(){}',b'<-x',b'F(a, b',b'T[[]T]',b'T{}',b'<-chan X',b'x.(T)',b'F[Z,]',b'[]int{',b'F[X,Y](v)',b'if x:=foo();x',b'A[B]{}',b'A[B]{b:c}.x',b'x := a[0]',b'x++',b'T[P *C]',b'T[P *C,]',b'x/']
    between=[b'',b' ',b'\n',b'/*\n*/',b'//q\n',b';',b',',b'.',b'\n\n',b'\r',b'/*/',b'*/']
    tails=[b'{f()} }',b'{} }',b'(1)}',b'}',b'\n',b',x)}',b'{x:y}}',b'[T](x) }',b'{}} else {} }',b'\nfunc F(){}',b'=x}',b'()',b'+2}',b'\nvar z=1\n']
    for i in range(1500):
        a,b,c,d=map(rng.choice,[prefix,mids,between,tails])
        s=a+b+c+d
        for x in [a+b+c+rng.choice(tails),rng.choice(prefix)+b+c+d,a+b+rng.choice(between)+d,a+b+c+d[:rng.randrange(len(d)+1)]]:
            yield x,s
if __name__=='__main__':test(list(instances()))
