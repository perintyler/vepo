import hashlib,sys,json,random,ast
from collections import Counter
from pathlib import Path

def observe(s,cuts):
    result=[]
    for i in sorted(cuts):
        a=s[:i]
        result.append((a.count('\n'),len(a)-1-a.rfind('\n')))
    return result

def free(rows,cuts,w):
    base=''.join(s for s,t in rows)
    n=len(base)
    assert 0 in cuts and n in cuts
    tail=[False]*n
    final=False
    for i in reversed(range(n)):
        if i+1 in cuts:final=False
        tail[i]=not final
        if base[i]=='\n':final=True
        w['back']+=1
    z=0;j=0
    for k,(s,t) in enumerate(rows):
        ok=True;delta=0
        for a,b in zip(s,t,strict=True):
            delta+=int(a=='\n')-int(b=='\n')
            if tail[j] and (a=='\n')!=(b=='\n'):ok=False
            j+=1
            if j in cuts:
                if delta:ok=False
                delta=0
            w['front']+=1
        if ok and not delta:z|=1<<k
    return z

def check(rows,cuts,w):
    n=len(rows)
    def string(x):return ''.join(p[(x>>i)&1] for i,p in enumerate(rows))
    want=observe(string(0),cuts)
    ok={x for x in range(1<<n) if observe(string(x),cuts)==want}
    z=free(rows,cuts,w)
    w['cases']+=1;w['vectors']+=1<<n
    w['attaining']+=len(ok);w['rectangular']+=1<<z.bit_count()
    for f in range(1<<n):
        x=f;works=True
        while x:
            w['subtests']+=1
            if x not in ok:works=False;break
            x=(x-1)&f
        assert works==(f&~z==0)
    return z,len(ok)

def inspect(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='3e1c03abe71d6859f48db911d67c6d3598d05ed6d68166ecae1a1ed48df43682'
    data=raw.decode()
    rows=ast.literal_eval('['+data.split('294] = [')[1].split('];')[0]+']')
    steps=[ast.literal_eval(s.strip()[1:-1]) for s in data.splitlines() if s.strip().startswith('&[(')]
    assert len(rows)==294 and len(steps)==210
    def lookup(q,b):
        return next((code,mask,mark) for hi,code,mask,mark in steps[rows[q]] if b<=hi)
    eligible=[]
    for q in range(294):
        code,idx,mark=lookup(q,10)
        if code>0 and mark==0:
            eq=[b for b in range(1,128) if b!=10 and lookup(q,b)[::2]==(code,0)]
            if eq:eligible.append((q,code-1,len(eq),32 in eq))
    print('eligible',eligible)
    def replay(body):
        q=9;trace=[]
        for i,c in enumerate(body+'*/'):
            code,mask,mark=lookup(q,ord(c))
            assert code>0 and not mark
            trace.append((q,code-1))
            q=code-1
        return trace,q,lookup(q,0)
    a=replay('a\nb\nc');b=replay('\nab\nc')
    assert a==b and a[1]==163 and a[2][2]!=0
    print('body',a)
def main():
    rng=random.Random(321219);w=Counter()
    for _ in range(600):
        rows=[]
        for _ in range(rng.randrange(7)):
            n=rng.randint(1,5)
            rows.append(tuple(''.join(rng.choice('ab\n') for _ in range(n)) for _ in range(2)))
        n=sum(len(a) for a,b in rows)
        cuts={0,n}|{i for i in range(n) if rng.randrange(4)==0}
        check(rows,cuts,w)
    print('tiny',dict(w))
    for tag,rows,cuts,exp in [
      ('column',[('a\n','\na')],{0,2},(0,1)),
      ('row',[('a\n','\n\n')],{0,2},(0,1)),
      ('reset',[('a\n','\na'),('b\nc','b\nc')],{0,5},(3,4)),
      ('mark',[('a\n','\na'),('b\nc','b\nc')],{0,2,5},(2,2)),
      ('joint',[('\n',' '),(' ','\n'),('\n','\n')],{0,3},(4,4)),
      ('ten',[('\n |',' \n|')]*10+[('\n','\n')],{0,31},(2047,2048))]:
        t=Counter();got=check(rows,cuts,t);assert exp==got
        print(tag,got,dict(t))
    inspect(sys.argv[1])
if __name__=='__main__':main()
