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
rng=random.Random(246)
vocab=[b'a',b'T',b'1',b',',b'(',b')',b'{',b'}',b'[',b']',b'=',b':=',b':',b';',b' ',b'\n',b'.',b'*',b'//',b'/*',b'*/',b'func',b'if',b'var',b'go',b'return',b'range',b'@',b'']
def mutate(s):
    i=rng.randrange(len(s)+1)
    j=min(len(s),i+rng.choice([0,0,1,1,2,3,6]))
    return s[:i]+rng.choice(vocab)+s[j:]
def instances():
    stems=[b'func f[T any](x T) T {return x}',b'func f(){for i := range a { a[i]++ }}',b'type T[A any] struct{ x [1]A }',b'func f(){if T{1}.x {a()}}',b'var a = f[T](x)',b'func f(){ x:= A[B,C]{y:z}; _ = x }',b'func f(){go func(){f()}()}',b'func f(){return (a}',b'var x = []int{1,2,3}',b'func f(){switch x:=v.(type){case T:}}',b'func f(){if x<y {a()} else {b()}}',b'var x= f(1, "a", nil,)',b'func f(){return g(h(1),2)}']
    for i in range(1440):
        a=rng.choice(stems)
        prefix=rng.choice([b'package p\n',b'',b'package p\nvar q = 0\n'])
        suffix=rng.choice([b'\n',b'\nvar z=1\n',b'\nvar x = )\n',b''])
        b=mutate(a)
        c=mutate(b)
        for x,y in [(a,b),(c,b),(b,a),(b,b if i%12==0 else c)]:
            yield prefix+x+suffix,prefix+y+suffix
if __name__=='__main__':test(list(instances()))
