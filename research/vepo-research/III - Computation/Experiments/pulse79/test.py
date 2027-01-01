# Four ordered threshold masks for >= -1,0,1,2; all bits in the word represent live lanes.
from collections import Counter
import random
W=32
U=(1<<W)-1
def mask(values,test):
    return sum(int(test(x))<<j for j,x in enumerate(values))
def cuts(values):
    return tuple(mask(values,lambda x:x>=k) for k in (-1,0,1,2))
def suffix(h,d):
    a,b,c,e=h
    u,v,w,z=d
    return c|(b&u)|(a&w),c|(b&v)|(a&z),e|(c&u)|(b&w),e|(c&v)|(b&z)
def move(d,p,n,normalize,stats):
    a,b,c,e=d
    # D + X >= k via X in -1,0,1.
    q=U^n
    lower=p|(a&q)|b
    zero=(p&a)|(q&b)|c
    high=(p&c)|(q&e)
    if not normalize:
        stats['logic']+=15
        return (lower,zero,(p&b)|(q&c)|e,high),0,0
    odd=((a^b)|(c^e))^(p|n)
    stats['logic']+=20
    return (U,zero|(U^odd),zero&odd,0),high,lower^U
class Pulse:
    def __init__(self,base,L):
        self.clock=0
        self.L=L
        self.d=[cuts([(1 if x>=0 else -1)*((abs(x)>>i)&1) for x in base]) for i in range(L)]
        self.h=[cuts([0]*W)]*(L+1)
        for i in reversed(range(L)):self.h[i]=suffix(self.h[i+1],self.d[i])
        self.stats=Counter()
    def update(self,delta):
        L=self.L
        self.clock=(self.clock+1)&((1<<L)-1)
        t=self.clock
        _,q,p,_=self.d[0]
        self.d[0],p,n=move(delta,p,U^q,True,self.stats)
        self.stats['logic']+=1
        h=1
        while h<L:
            normalize=not (t&1)
            if not normalize and not (p|n):break
            self.d[h],p,n=move(self.d[h],p,n,normalize,self.stats)
            h+=1
            t>>=1
            if not normalize:break
        assert not p|n
        for i in range(h-1,-1,-1):
            self.h[i]=suffix(self.h[i+1],self.d[i])
        self.stats['visits']+=h
        self.stats['logic']+=16*h
        self.stats['peak']=max(self.stats['peak'],h)
        return self.h[0][1]
class Binary:
    def __init__(self,base,L,bias):
        self.bits=[mask(base,lambda x:((x+bias)>>i)&1) for i in range(L+1)]
        self.bias=bias
        self.stats=Counter()
    def update(self,delta):
        a,b,c,e=delta
        # Masks for +1, -1, +2, -2.
        p,n=c^e,a^b
        self.stats['logic']+=3
        extra=e,U^a
        h=0
        for j,x in enumerate(self.bits):
            if j==1:
                p|=extra[0];n|=extra[1]
                self.stats['logic']+=2
            if not (p|n):
                if j==0:continue
                break
            h+=1
            self.bits[j]=x^(p|n)
            self.stats['logic']+=2
            if j==len(self.bits)-1:break
            p,n=p&x,n&(U^x)
            self.stats['logic']+=3
        self.stats['visits']+=h
        self.stats['peak']=max(self.stats['peak'],h)
        self.stats['logic']+=1
        ge=U^self.bits[-1]
        if not self.bias:return ge
        nz=0
        for v in self.bits[:-1]:nz|=v
        self.stats['compare']+=len(self.bits)
        return ge&nz
def classify(d):
    return tuple(int(d>=k)*U for k in (-1,0,1,2))
def unit():
    for d in range(-2,3):
        for h in range(-2,3):
            assert suffix(classify(h),classify(d))==classify(2*h+d)
        for v in (-1,0,1):
            p,n=(U if v>0 else 0),(U if v<0 else 0)
            res,a,b=move(classify(d),p,n,True,Counter())
            z=d+v
            q=int(z>=2)-int(z<=-2)
            assert res==classify(z-2*q) and (a-b)==U*q
            if abs(z)<=2:assert move(classify(d),p,n,False,Counter())[0]==classify(z)
unit()

from pathlib import Path
import json
root=Path(__file__).parent.parent/'forks75'
setup=json.loads((root/'payload1.setup').read_text())
ledger=json.loads((root/'payload1.ledger').read_text())
table=setup['table']
def issue(w):return table[2*(w&63).bit_count()+(w>>6).bit_count()]
a,b,c=b'package p\nfunc f( func x 1 for func /*',b'\n*/ {/*',b'\n*/ int .) {}\n\nfunc g() {}\n'
model=a+b'@'*6+b+b'@'*6+c
def initial(e):
    r=next(x['response']['result']['structuredContent'] for x in ledger[1:] if x['request']['params']['arguments']['delta']==e['pin'])
    assert r['delta_id']==e['pin'] and r['digest']==e['after']
    data=r['content'].encode()
    assert all((x in (10,32) if y==64 else x==y) for x,y in zip(data,model,strict=True))
    bits=[int(x==10) for x,y in zip(data,model) if y==64]
    assert 2*sum(bits[:6])+sum(bits[6:])==e['state']
    return sum(x<<j for j,x in enumerate(bits))
bases=list(map(initial,setup['edges']))
assert len(set(bases))==32
rng=random.Random(76261219)

score=lambda w:2*(w&63).bit_count()+(w>>6).bit_count()-5
def real():
    data=bases.copy()
    for j in range(4096):
        for k in range(W):
            data[k]^=1<<rng.randrange(12)
        values=[score(x) for x in data]
        assert all((v>=0)==(issue(w)==table[-1]) for v,w in zip(values,data))
        yield values
def irregular(xs):
    for i in range(4096):
        xs=[x+rng.randrange(-2,3) for x in xs]
        yield xs
def opposite(xs):
    for i in range(2048):yield [x+(1-i%2) for x in xs]
total=0
def test(label,xs,L,stream):
    global total
    P=Pulse(xs,L)
    B=Binary(xs,L,0)
    A=Binary(xs,L,1)
    scalars=0
    for j,ys in enumerate(stream,1):
        diffs=[y-x for x,y in zip(xs,ys)]
        assert max(map(abs,diffs))<=2 and max(ys)<(1<<L)-1 and min(ys)>-(1<<L)
        t=cuts(diffs)
        expected=mask(ys,lambda y:y>=0)
        obs=P.update(t)
        assert obs==expected and B.update(t)==expected and A.update(t)==expected,(label,j)
        if j<=64 or j%127==0:
            for k,y in enumerate(ys):
                exact=sum((sum((x>>k)&1 for x in digit)-2)<<i for i,digit in enumerate(P.d))
                assert y==exact
        xs=ys
        total+=1
        scalars+=W
    assert P.stats['visits']<3*j
    print(label,L,j,scalars,dict(P.stats),dict(B.stats),dict(A.stats))
test('saved',list(map(score,bases)),4,real())
for L in (4,16,32,64,128,256):
    for base in (-1,-2):
        xs=[base]*W
        test('adj'+str(base),xs,L,opposite(xs))
    xs=[-1 if i%2 else -2 for i in range(W)]
    test('mixed',xs,L,opposite(xs))
    test('quiet',[2]*W,L,([2]*W for _ in range(512)))
    if L>=16:
        xs=[rng.randrange(-(1<<(L-1)),1<<(L-1)) for i in range(W)]
        test('random',xs,L,irregular(xs))
print('events',total)
assert total<=120000 and total*W<=4000000

