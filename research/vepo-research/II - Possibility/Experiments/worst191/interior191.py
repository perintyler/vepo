from joint191 import *
a=Groups(list(range(3)),[(-2,1)])
g=Graph((2,2,2,1),(0,0,0,0),{1:{0:((0,2),(1,0)),1:((0,0),(1,2))},2:{2:((0,0),(1,0))}},[1],Work())
A=[(1,1),(1,1),(1,0)]
j=Joint(g,a,A)
for x in (0,7):
    D=observe182(g,vector(x,4),1)[0]
    assert all(len(v)==1 for v in D)
v,S=j.maximum()
assert v==2 and S==4
print("endpoint",1,"interior",v,j.check(S,v))
