from allow776 import *
from choice776 import solve
from math import gcd

class Runner:
    def __init__(self):
        self.args,self.z,self.d,self.counts,self.prices,self.L,_,_=double()
        self.n=self.z.counts[self.d]
        self.calls=self.runs=self.trials=0
        self.base=Path(__file__).parent.parent
        self.inc=int((self.base/'caps775/scope.log').read_text().splitlines()[1].split()[2])
    def point(self,x):
        h=sum(self.n-k if j in x else k for j,k in enumerate(self.counts))
        return sum(self.prices[j] for j in x),h,frozenset(x)
    def check(self,pt):
        c,h,x=pt
        assert self.point(x)==pt
        w=Budget()
        d,r=self.z.address(x,w)
        assert self.d==d and self.z.select(d,r,w)==x
        bill,old,new,ctrl=witness(*self.args,x,d)
        assert bill[1]==c
        print("checked",bill,r,dict(ctrl))
    def roots(self):
        def get(prefix,run):
            line=next(l for l in (self.base/run/'scope.log').read_text().splitlines() if l.startswith(prefix))
            x=ast.literal_eval(line[line.index('['):line.index(']')+1])
            return self.point(x)
        lo=get("bound False ","split774")
        hi=get("exact False 5 ","resolve776")
        for c,h,x in (lo,hi):
            assert 400 not in x and 1464 not in x
            assert self.z.address(x,Budget())[0]==self.d
        assert (lo[0],hi[0])==(64776,66461)
        return lo,hi
    def oracle(self,pins,a,b):
        if self.calls>=15:raise OverflowError("calls")
        self.calls+=1
        w=Budget()
        x,h,c,t,r=solve(self.z,self.d,self.counts,w,self.prices,a,b,pins)
        self.trials+=w['trials']
        assert self.trials<40000000
        lower=(a*h+b*c-b*self.L+a-1)//a
        print("step",self.calls,sorted(pins),c,h/self.n,lower/self.n,self.inc/self.n)
        print("point",self.calls,a,b,h,c,t,r,sorted(x))
        if c<=self.L and h<self.inc:
            self.check((c,h,x))
            self.inc=h
        return (c,h,x),lower
    def filter(self,pins,a,b):
        if self.runs>=3:return False
        self.runs+=1
        gc.collect()
        w=Budget()
        try:t=exact(self.z,self.d,self.counts,self.prices,self.L,self.inc,a,b,w,pins)
        except OverflowError as e:
            print("unknown",sorted(pins),str(e),dict(w))
            return False
        if not t:print('empty',sorted(pins),dict(w))
        else:
            x,h,c,r=t
            self.check((c,h,x))
            self.inc=min(self.inc,h)
            print("winner",sorted(pins),h/self.n,c,r,dict(w))
            print('solution',h,sorted(x))
        return True
    def bracket(self,pins,lo,hi,depth):
        while True:
            assert lo[0]<=self.L<hi[0] and lo[1]>hi[1]
            a,b=hi[0]-lo[0],lo[1]-hi[1]
            g=gcd(a,b)
            a,b=a//g,b//g
            pt,lb=self.oracle(pins,a,b)
            if lb>self.inc:
                print("excluded",sorted(pins))
                return
            c,h,_=pt
            assert a*h+b*c<=a*lo[1]+b*lo[0]
            if a*h+b*c==a*lo[1]+b*lo[0]:break
            assert lo[0]<c<hi[0]
            if c<=self.L:lo=pt
            else:hi=pt
        print("chord",sorted(pins),lo[0],hi[0])
        if self.filter(pins,a,b):return
        if depth==2:
            print("pending",sorted(pins))
            return
        j=max(lo[2]^hi[2],key=lambda i:(self.prices[i],i))
        print('split',j,self.prices[j])
        for side,p in enumerate((lo,hi)):
            child=pins|{self.z.signs[j] if j in p[2] else -self.z.signs[j]}
            q,lb=self.oracle(child,4*a,(5 if side else 3)*b)
            if lb>self.inc:
                print('excluded',sorted(child))
                continue
            if (q[0]>self.L)==bool(side):
                p=q
                alpha,beta=(1,self.n*len(self.prices)+1) if side else (sum(self.prices)+1,1)
                q,lb=self.oracle(child,alpha,beta)
                if lb>self.inc:
                    print('excluded',sorted(child))
                    continue
                if (q[0]>self.L)==bool(side):
                    assert not side
                    self.check(q)
                    print('lex',sorted(child),q[0],q[1]/self.n)
                    continue
            self.bracket(child,q if side else p,p if side else q,depth+1)
if __name__=="__main__":
    s=Runner()
    try:s.bracket({-s.z.signs[400],-s.z.signs[1464]},*s.roots(),0)
    except OverflowError as e:print('stopped',str(e))
    print('used',s.calls,s.runs,s.trials)

