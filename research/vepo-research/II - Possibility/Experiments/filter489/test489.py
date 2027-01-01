from verify489 import *
from fixed489 import compile_file
L=Work()
D=[(set(),{"aa","bbb"}),(set(),{"aa","bbc"}),({"bba"},{"bbb"}),(set(),set())]
f,C=discover(D,set(),L)
ts={}
for n in [2,3]:
    ts[n]=Lazy(n,set(),{s.encode() for s in C if len(s)==n},{b"a"*n:2,b"b"*n:4},L)
models={n:make(t,C,L) for n,t in ts.items()}
for compact in [True,False]:
    menus={2:[0],3:[0,1,2]}
    src,size,a=compile_file(ts,models,menus,4,L,compact)
    if compact:assert len(a["stride"])>1
    print(compact,size,replay(0,0,src,ts,list(range(4)),D,set(),menus,L))
print(dict(L))
