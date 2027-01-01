from functools import cache
from math import comb
from fractions import Fraction
used=0
class End(Exception): pass
def reserve():
    global used
    if used==435000:raise End
    used+=1

def test(n):
    m=n//2
    a=(1<<(m-1))-1
    root=1<<(n-1)
    def f(x):
        return int((x&(root-1)).bit_count()>=m or x==root|a)
    def signature(no):
        return (len(no),sum(Fraction(1,comb(n-1,x.bit_count())) for x in no))
    for i,j in [(1,a+1),(a+1,a+1),(1,1),(a+1,1),(a+1,2*(a+1)),(1,2)]:
        def possible(x):
            b=j if x&root else i
            return f(x&~b)!=f(x|b)
        intended=tuple(x for x in range(1<<n) if possible(x) and not f(x))
        @cache
        def best(z,u):
            reserve()
            if u.bit_count()==1:
                if f(z)==f(z|u):return ()
                if possible(z) and possible(z|u):return (z,)
                return None
            if f(z)==f(z|u):return ()
            res=None
            b=u
            while b:
                reserve()
                v=b&-b
                b^=v
                left=best(z,u^v)
                if left is None:continue
                right=best(z|v,u^v)
                if right is None:continue
                if res is None or len(left)+len(right)<len(res):
                    res=left+right
                    if not res:break
            return res
        achieved=best(0,2*root-1)
        assert set(achieved)<=set(intended)
        print(n,i,j,signature(intended),signature(achieved),used)
        if signature(achieved)[1]>1:
            print(achieved)
            return True

try:
    for n in (6,8,10,12):
        if test(n): break
except End: print("guard")
print("units",used)

