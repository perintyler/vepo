from pathlib import Path
import subprocess,sys,hashlib
here=Path(sys.argv[3])
p='package p\n'
t='var x = )\n'
g='/*@@\n*/\n'
b='/*@@@@@@\n*/\n'
l='var a int\n'
a=p+g+l+g+l+g+l
fixtures={
 'clean':a,
 'nonleading':p+b+t,
 'many':a+t,
 'deep':a+l*16+t,
 'front':b+p+t,
 'header':p+b+'func f(x int) { return 0 }\n',
 'before':p+t+g+l,
 'cross':p+'func f(x '+g+') { = }\n',
 'badleft':p+'var x = '+g+'+\n',
 'raw':p+'var s = @@\n0\n',
 'line':p+'//@@\n'+t,
 'string':p+'var a = \x60@@\n\x60\n',
 'noreset':p+'/*@@*/\n'+t,
 'eof':p+g+'func f(',
 'unterminated':p+'/*@@\n',
 'later':p+g+'func f(){ var x = ) }\n',
 'before_end':p+g+'func f(){ x := 1 + }\n',
 'wide':p+'/*'+'@'*64+'\n*/\n'+l*4+t,
}
def encode(z):return str(len(z)).encode()+b'\n'+z
def invoke(exe,data):
    return subprocess.run([exe],input=data,stdout=subprocess.PIPE,check=True).stdout
def shift(label,delta):
    if label=='clean':return label
    n,tail=label.split(':',1)
    return str(int(n)+delta)+':'+tail
direct=[]
sample=[]
meta=[]
for tag,f in fixtures.items():
    k=f.count('@')
    def source(bits):
        it=iter(range(k))
        return ''.join(x if x!='@' else '\n' if bits>>next(it)&1 else ' ' for x in f).encode()
    default=sum(1<<j for j in range(0,k,2))
    mask=bytes(48+int(x=='@') for x in f)
    for ref in [default,0,2**k-1]:
        sample.append(encode(source(ref))+mask)
    choices=list(range(2**k)) if k<=6 else [0,default,2**k-1,*[1<<j for j in range(k)]]
    meta.append((tag,k,default,choices,len(direct)))
    direct.extend(encode(source(x)) for x in choices)
assert len(sample)+len(direct)<=850
print('direct',len(direct),'instrumented',len(sample),flush=True)
for name,seq in [('shadow',sample),('direct',direct)]:
    print(name,'input',hashlib.sha256(b''.join(seq)).hexdigest())
result=invoke(sys.argv[1],b''.join(sample))
(here/'shadow.txt').write_bytes(result)
control=b''.join(invoke(sys.argv[2],b''.join(direct[i:i+200])) for i in range(0,len(direct),200))
(here/'direct.txt').write_bytes(control)
sizes,*lines=result.decode().splitlines()
plain=control.decode().splitlines()
assert len(plain)==len(direct) and len(lines)==len(sample)
print(sizes)
calls=sum(int(row.split('\t')[1]) for row in plain)
assert calls<2000000
print('direct messages',calls)
it=iter(lines)
certified=checks=steps=0
for tag,k,default,choices,j in meta:
    expected={x:plain[j+i].split('\t')[2] for i,x in enumerate(choices)}
    results=[]
    for ref in [default,0,2**k-1]:
        raw,label=next(it).split('\t')
        bad,n,adds,subs,fees,points,original,bits=map(int,raw.split())
        assert ref==original and expected[ref]==label,(tag,ref,label,expected[ref])
        steps+=n
        if not bad:
            certified+=1
            for x,row in expected.items():
                prediction=shift(label,(x&bits).bit_count()-(ref&bits).bit_count())
                assert row==prediction,(tag,ref,x,bits,row,prediction)
                checks+=1
        results.append((bad,bits,fees))
    print(tag,k,len(expected),len(set(expected.values())),expected[default],results)
print('accepted',certified,'direct comparisons',checks,'shadow steps',steps)

