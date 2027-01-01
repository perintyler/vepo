from relation241 import *
from fixed239 import build
for t,kind,g,s,T,h,B,w in traces():
    if kind!='cycle':continue
    h=h[:len(B)]
    old,A=linear(g,T,h,w)
    L,U=signs(g,A)
    G,S,Q,restore,off=fix(g,s,A,L,U)
    for k in [1,1000,100000]:
        x,y=Work(),Work()
        r=onset(g,s,A,k,x)
        q=onset(G,S,Q,k,y)
        assert r[-1]==q[-1]+off
        print(t,k,r[:-1],q[:-1],x['visit'],y['visit'],flush=True)
for m in [2,3,5,7,11,13,17,19,23,29,31,37]:
    g,A,b,_=build([0]*(m-1)+[1])
    w=Work()
    print('ring',m,onset(g,[1]*len(g.ids),A,1,w),w,flush=True)
