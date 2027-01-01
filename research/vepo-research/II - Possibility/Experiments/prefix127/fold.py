from fixed import *
from tryfirst import run

class Fold(FirstFixed):
    def __init__(self,d,F,w):
        super().__init__(d,F,w)
        self.intern={}
        self.rows=[]
        self.ids=cache(self.ids)
        self.count=cache(self.count)
        self.zero=self.e.get(0,0)
    def ids(self,u):
        g,kids=self.profile(u)
        key=(u.bit_count(),g,tuple(sorted((self.ids(v),a) for v,a in kids)))
        if key not in self.intern:
            self.intern[key]=len(self.rows)
            self.rows.append(key)
        return self.intern[key]
    def strip(self,h):
        z=(h//self.zero)&self.mask if self.zero else 0
        return h-z*self.zero,z
    def accepted(self,i,h):
        n,g,hist=self.details(h)
        m,score,_=self.rows[i]
        if g+score>0:return 0
        h,z=self.strip(h)
        return self.count(i,h)*(factorial(n+m)//factorial(n+m-z))
    def count(self,i,h):
        self.w.add('path',1,1000000)
        if not (i or h):return 1
        return self.step(i,h)
    def step(self,i,h):
        _,_,hist=self.details(h)
        _,_,kids=self.rows[i]
        self.w.add('steps',len(kids)+len(hist),20000000)
        return sum(self.accepted(k,h+a) for k,a in kids)+sum(t*self.accepted(i,h-e) for e,t in hist)
    def drop(self,u,h):
        h,z=self.strip(h)
        n=self.details(h)[0]+u.bit_count()
        self.w['profiles']=len(self.intern)
        return self.step(self.ids(u),h)*(factorial(n+z-1)//factorial(n-1))
if __name__=='__main__':run(Fold,['021'])
