from cube import *
from copy import copy
from functools import cache
def orientations(f):
    z=copy(f)
    z.old,z.new=f.new,f.old
    z.a,z.b=f.b,f.a
    return f,z

class CounterDP:
    def __init__(self,f,L,w):
        self.f,self.L,self.w=f,L,w
        self.memo={}
        self.safe=[]
    def count(self,x):
        w=self.w
        f=self.f
        if x in self.memo:return self.memo[x]
        w['dp']+=1
        if w['dp']>1000000:raise OverflowError('dp')
        for hi in self.safe:
            w['arc']+=1
            if w['arc']>10000000:raise OverflowError('arc')
            if not x&~hi:return factorial(x.bit_count())
        charge(w,len(f.old)+len(f.new))
        if f.cost(x)>self.L:
            w['illegal']+=1
            value=0
        elif exact(f,self.L,0,x,w):
            self.safe.append(x)
            value=factorial(x.bit_count())
        else:
            w['branch']+=1
            value=sum(self.count(x^b) for b in bits(x))
        self.memo[x]=value
        return value

def solve(f,L,p,w,method=CounterDP):
    before,after=[method(z,L,w) for z in orientations(f)]
    ans=0
    for b,rel,c in boundary(f,p,L,w):
        lo,avoid,*_=rel
        free=f.U&~(lo|avoid)
        assert sum(c)==1<<free.bit_count()
        t=free
        while True:
            x=lo|t
            w['masks']+=1
            if w['masks']>1000000:raise OverflowError('masks')
            ans+=before.count(x)*after.count(f.U^(x|b))
            if not t:break
            t=(t-1)&free
    return ans
def run(method):
    for tag in cases:
        f,path,L=get(tag)
        p=plan(tag)
        w=Counter()
        try:v=solve(f,L,p,w,method)
        except OverflowError as e:
            print(tag,'cap',e,w,flush=True)
            continue
        floor=json.loads((base/'blocks121'/(tag+'exact.json')).read_bytes())[1]
        assert floor<=v<=factorial(f.n)
        print(tag,v,w,flush=True)
if __name__=='__main__':run(CounterDP)
