from orient497 import *
L=Work()
D=[(set(),{"aa","bbb"}),(set(),{"aa","bbc"}),({"bba"},{"bbb"}),(set(),set())]
f,C=discover(D,set(),L)
ts={}
for n in [2,3]:
    ts[n]=Lazy(n,set(),{s.encode() for s in C if len(s)==n},{b"a"*n:2,b"b"*n:4},L)
models={n:make(t,C,L) for n,t in ts.items()}
for compact in range(16):
    menus={2:[0],3:[0,1,2]}
    src,size,a,p,e=compiling(ts,models,menus,4,L,compact)
    print(compact,size,replay(15^compact,p,e,0,src,ts,list(range(4)),D,set(),menus,L))
print(dict(L))
