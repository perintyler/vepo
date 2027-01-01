"""Compile compact identification schedules. No expansion into code words."""
from functools import cache
import json

@cache
def cap(t,k):
    if k==1:
        return 2**t
    if t<k-1:
        return 0
    return min(2**t//k,cap(t-1,k)+cap(t-1,k-1))


class Builder:
    def __init__(self):
        self.nodes = []
        self.index = {}

    def make(self,t,k,g,h=0):
        key = t,k,g,h
        if key in self.index:
            return self.index[key]
        assert 0<=h<=g and k>=1 and t>=0 and g*k+h<=2**t, key
        if g==0 or (k==1 and h==0):
            how = []
        elif g<=cap(t,k+1) and h>0:
            how = [self.make(t,k+1,cap(t,k+1))]
        elif h==0 and g<cap(t,k):
            how = [self.make(t,k,cap(t,k))]
        else:
            assert t and k>=2, key
            whole = max(h,g-cap(t-1,k-1))
            other = g-whole
            peel = min(other,2**(t-1)-whole*k-h)
            assert peel>=0, key
            how = [self.make(t-1,k,whole,h),self.make(t-1,k-1,other,other-peel)]
        pos=len(self.nodes)
        assert pos<50000
        self.nodes.append([*key,*how])
        self.index[key]=pos
        return pos


if __name__=="__main__":
    b=Builder()
    for t in range(1,129):
        for k in range(2,t+2):
            b.make(t,k,cap(t,k))
    target=2**128//128
    assert cap(163,128)<target<=cap(164,128)
    b.make(164,128,cap(164,128))
    b.make(164,128,target)
    print(json.dumps(b.nodes,separators=(",",":")))
