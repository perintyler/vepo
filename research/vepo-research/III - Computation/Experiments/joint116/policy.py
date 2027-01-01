from functools import cache
from math import inf
class Solver:
    def __init__(self,variant='full'):
        self.steps=0
        self.variant=variant
        self.plan=cache(self._plan)
    def _plan(self,u,h,d,k,b):
        if b<0:return (inf,0,0)
        if u+h==0:return (0,0,0)
        if k==0:return (inf,0,0)
        if not u or not d:return (0,u,h)
        return self.search(u,h,d,k,b)
    def search(self,u,h,d,k,b):
        best=(inf,0,0)
        for a in range(u+1):
            for c in range(h+1):
                if not a+c:continue
                if self.variant=='delay' and k>1 and c:continue
                after=self.plan(u-a,h-c,d,k-1,b)[0]
                self.steps+=1
                if after>=best[0]:continue
                for j in range(1,a+1):
                    if self.variant=='ends' and 1<j<a:continue
                    self.steps+=1
                    loss=j-1+self.plan(u-j,h+j-1,d-1,k,b-(a+c-1))[0]
                    after=max(after,loss)
                    if after>=best[0]:break
                if after<best[0]:best=(after,a,c)
        return best

