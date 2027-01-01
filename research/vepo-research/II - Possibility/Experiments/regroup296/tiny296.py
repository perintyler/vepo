from regroup296 import *
n=lost=0
for m in range(1,10):
    c=require(1,list(range(2,2+m)))
    for s in product((False,True),repeat=m+1):
        valid=not s[0] or any(s[1:])
        assert valid==any(s[abs(x)-1]==(x>0)for x in c)
        lost+=int(valid and s[0]and not s[1])
        n+=1
print("checked",n,"anchor would reject",lost)
assert require(1,[0,2])is None and require(1,[1,3])is None
