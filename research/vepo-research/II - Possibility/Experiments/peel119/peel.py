from graphs import *
from mincut import cut
from endpoint import Family,bits,Random
from migration_order import Scheduler,Budget
class Data(Family):
    def __init__(self,fixture,rev=False):
        super().__init__(fixture=fixture)
        if rev:
            self.a,self.b=self.b,self.a
            self.new,self.old=self.old,self.new
        self.work=Counter()
        self.s=Scheduler(list(range(self.n)),self.a,self.b,Budget())
    def charge(self,n):
        self.work['terms']+=n
        assert self.work['terms']<=10000000
    def value(self,C,b):
        if C==b:return 0
        self.work['queries']+=1
        return cut(self,C^b,b,self.work)[0]
    def peel(self,exact):
        C=self.U
        best=0,0
        while C:
            v,b=min(((self.value(C,b) if exact else self.s.forced(C,b)),b) for b in bits(C))
            best=max(best,(v,C))
            C^=b
        v,C=best
        cert=min(self.s.forced(C,b)+len(self.s.pack(C,b)) for b in bits(C))
        assert not exact or cert<=v
        return best,cert
def test():
    rng=Random(11901)
    for n in range(2,7):
        for _ in range(8):
            g=[[] for _ in range(5)]
            m=[rng.randrange(1<<n) for _ in g]
            f=Data((g,m,n))
            val=max(min(min(f.cost(x) for x in range(1<<n) if x&C==C^b) for b in bits(C)) for C in range(1,1<<n))
            assert f.peel(True)[0][0]==val
if __name__=='__main__':
    test()
    for tag,r in history.items():
        raw=loadgraph(tag)
        p=r['schedule']['plan']
        high=min(r['insertion'],p['upper'])
        print(tag,'bounds',p['lower'],high,flush=True)
        for rev in (False,True):
            f=Data(raw,rev)
            cheap,pack0=f.peel(False)
            exact,pack=f.peel(True)
            print('reverse' if rev else 'forward',cheap[0],pack0,exact,pack,dict(f.work),f.s.charge.__self__,flush=True)
            assert max(cheap[0],pack0)<=exact[0]<=high
