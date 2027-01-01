import sys,random,hashlib,subprocess
from pathlib import Path
out=Path(sys.argv[3])
rng=random.Random(64261219)
pit=b'/*'
end=b'\n*/'
def pair(a,b,m,k):
    return a+pit+b'\n'*k+b' '*(m-k)+end+b
def dec(s,label):
    if label=='clean':return None
    line,col,msg=label.split(':',2)
    starts=[0]+[i+1 for i,x in enumerate(s) if x==10]
    off=starts[int(line)-1]+int(col)-1
    assert 0<=off<=len(s) and s.count(10,0,off)==int(line)-1
    return off,msg
cost=dict(direct=0,shadow=0,messages=0,steps=0)
def run(test,shadow=False):
    key='shadow' if shadow else 'direct'
    assert len(test)+cost['direct']+cost['shadow']<=2400
    if shadow:assert len(test)+cost['shadow']<=400
    cost[key]+=len(test)
    for j in range(0,len(test),200):
        data=b''
        for a,b,m,k in test[j:j+200]:
            s=pair(a,b,m,k)
            assert len(s)<512
            data+=str(len(s)).encode()+b'\n'+s
            if shadow:data+=b'0'*(len(a)+2)+b'1'*m+b'0'*(len(b)+3)
        r=subprocess.run([sys.argv[2 if shadow else 1]],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        rows=r.stdout.decode().splitlines()[int(shadow):]
        assert len(rows)==len(test[j:j+200])
        for case,row in zip(test[j:j+200],rows,strict=True):
            if shadow:
                info,label=row.split('\t')
                flags,steps,*_=map(int,info.split())
                cost['steps']+=steps
            else:
                _,msgs,label=row.split('\t')
                flags=None
                cost['messages']+=int(msgs)
            assert cost['steps']+cost['messages']<2000000
            yield dec(pair(*case),label),flags,label

def tests():
    seen=set()
    head='package p\n'
    tokens='x y 1 ( ) [ ] { } { ) ; : , + = := . return var if for func type int *'.split()
    for i in range(450):
        prefix,tail=rng.choice([('func f() { ',' }\n'),('func f( ',') {}\n'),('var a = ','\n'),('type t struct { ',' }\n'),('','\n'),('func f() { if ',' { return } }\n')])
        while True:
            left=' '.join(rng.choices(tokens,k=rng.randint(1,5)))
            right=' '.join(rng.choices(tokens,k=rng.randint(1,5)))
            extra=rng.choice(['','\nvar z int\n','\nfunc g() {}\n','\n'])
            a=(head+prefix+left+' ').encode()
            b=(' '+right+tail+extra).encode()
            if (a,b) not in seen:break
        seen.add((a,b))
        for m in (80,6):yield a,b,m
def controls(rows):
    cases=[(*row,k) for row in rows for k in (0,row[2])]
    answers=list(run(cases))
    return [(case,answers[2*i],answers[2*i+1]) for i,case in enumerate(rows)]
def body(start,row):
    return start and not len(row[0])<=start[0]<len(row[0])+5+row[2]
def differs(record):
    row,x,y=record
    return x[0]!=y[0] and all(t[0] is None or body(t[0],row) for t in (x,y))
results=controls(list(tests()))
(out/'pairs.txt').write_text('\n'.join(map(repr,results))+'\n')
print('seed',64261219,'pairs',len(results),'total shifts',sum(x[2]!=y[2] for _,x,y in results))
changed=[r for r in results if differs(r)]
print('different underlying',sum(x[0]!=y[0] for _,x,y in results),'outside',len(changed))
compare=changed[:80]+[r for r in results if r[1][0]==r[2][0]][:60]
shadow=list(run([(*case,k) for case,x,y in compare for k in (0,case[2])],True))
examples=[]
for i,(case,x,y) in enumerate(compare):
    l,r=shadow[2*i:2*i+2]
    assert x[2]==l[2] and y[2]==r[2]
    if x[0]!=y[0]:
        assert l[1] and r[1],(case,l,r)
        examples.append((case,l,r))
print('accepted stable anchors',sum(not t[1] for t in shadow))
(out/'examples.txt').write_text('\n'.join(map(repr,examples))+'\n')
for r in examples[:7]:print(r)
print('only score flags',sum(not (x[1]|y[1])&2047 for _,x,y in examples))
print('cost',cost)

