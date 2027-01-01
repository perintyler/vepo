from functools import cache
from frontier import plan, recover

if not __debug__: raise RuntimeError
states=0
@cache
def opt(possible,left,d):
    global states
    states+=1
    assert states<=200000
    if len(possible)==1 and possible[0]==left: return 0
    if d<=0 or len(possible)>1<<d: return 10**8
    m=left
    value=10**8
    while m:
        good=tuple(x for x in possible if not x&m)
        bad=tuple(x for x in possible if x&m)
        if good:
            v=opt(good,left^m,d-1)
            if bad: v=max(v,opt(bad,left,d-1))
            value=min(value,m.bit_count()+v)
        m=(m-1)&left
    return value

for n in range(1,10):
    star=(0,)+tuple(1<<i for i in range(n))
    chain=tuple((1<<i)-1 for i in range(n+1))
    assert opt(chain,(1<<n)-1,n.bit_length())==n
    row=[]
    for d in range(1+(n-1).bit_length(),n+1):
        v=opt(star,(1<<n)-1,d)
        assert plan(n,d)[0]==v,(n,d,v,plan(n,d)[0])
        row.append(v)
    print("star",n,row)
for d in range(2,4):
    m=(1<<d)-1
    for P in range(1,11-m):
        n=m-1+P
        chain=tuple((1<<i)-1 for i in range(m))+((1<<n)-1,)
        expected=n+(P-1)*(d-1)
        assert opt(chain,(1<<n)-1,d)==expected
        assert opt(chain,(1<<n)-1,d+1)==n
        assert opt(chain[:-1],(1<<n)-1,d)==expected
print("states",states)
traces=0
for n in range(1,65):
    for d in range(1+(n-1).bit_length(),n+1):
        bound,program=plan(n,d)
        worst=0
        for u in [None,*range(n)]:
            calls=[]
            def test(keys):
                calls.append(len(keys))
                return None if u in keys else {i:2*i for i in keys}
            lost,output=recover(program,test)
            assert lost==u and output=={i:2*i for i in range(n) if i!=u}
            assert sum(calls)<=bound and len(calls)<=d
            worst=max(worst,sum(calls))
            traces+=1
        assert worst==bound
print("traces",traces)
for n in (8,64,256):
    print("panel",n,[plan(n,d)[0] for d in ((n-1).bit_length()+1,2*n.bit_length(),n//2,n)])
