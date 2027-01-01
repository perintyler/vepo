import sys,hashlib,subprocess
from collections import Counter
from pathlib import Path
print(sys.version)
P=Path(sys.argv[1])
assert hashlib.sha256(P.read_bytes()).hexdigest()=='ab5b9bc6c25ffef4efd65b5a875af1a2045caaeef6370cf7cad64e1e641f4ee6'
wallet=Counter()
def point(s):return s.count(b'\n'),len(s.rsplit(b'\n',1)[-1])
def packet(t,mode):
    l,r,old,new=t
    a=l+old+r
    b=l+new+r
    assert max(len(a),len(b))<=128
    return (' '.join(map(str,[len(a),len(b),len(l),len(l+old),len(l+new),mode,*point(l),*point(l+old),*point(l+new)]))+'\n').encode()+a+b
def run(ts,mode=0):
    wallet['parses']+=len(ts)*(6 if mode else 3)
    assert wallet['parses']<=30000
    p=subprocess.run([P],input=b''.join(packet(t,mode) for t in ts),capture_output=True,timeout=60)
    assert p.returncode==0,p.stderr[:200]
    it=iter(p.stdout.split(b'\n')[:-1])
    ans=[]
    for t in ts:
        if mode:old=next(it)
        inc=next(it);fresh=next(it)
        if mode:
            assert old==next(it) and fresh==next(it)==next(it)==next(it)
            print(t,mode,inc,fresh,flush=True)
        a,x=inc.split(b'\t');b,y=fresh.split(b'\t')
        if x!=y:
            wallet['issues']+=1
            if wallet['issues']<=5:print('issue',t,x,y,flush=True)
        wallet['nodes']+=a!=b
        ans.append((a!=b,x!=y))
    assert next(it,None)==None
    return ans
def confirm(t):
    for mode in [1,2]:
        assert run([t],mode)[0][0]
def minimize(t,field):
    while True:
        l,r,o,n=t
        ts=[]
        for d in range(max(len(l),len(r)),0,-1):
            for z in [0,1]:
                for j in range(len(t[z])-d+1):
                    u=list(t)
                    u[z]=u[z][:j]+u[z][j+d:]
                    ts.append(tuple(u))
        s=None
        for i in range(0,len(ts),96):
            batch=ts[i:i+96]
            s=next((x for x,m in zip(batch,run(batch)) if m[field]),None)
            if s:break
        if s is None:return t
        t=s
        print('reduce',t,wallet,flush=True)

t=(b'',b' trueifvarvar...)',b'',b'(')
confirm(t)
m=minimize(t,1)
print('minimal',m)
confirm(m)
for left in (b' ',b'\n',b'package p\n',b'package p\nfunc f(){',b'var a='):
    u=(left,*m[1:])
    print('left',left,run([u]))
print(wallet)
