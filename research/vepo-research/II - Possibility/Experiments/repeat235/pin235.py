from repeat235 import *
from clamp227 import signs,fix

def pinned(t,kind,g,s,T,h,B,w,k):
    h=h[:len(B)]
    old,A=linear(g,T,h,w)
    L,U=signs(g,A)
    G,S,Q,restore,offset=fix(g,s,A,L,U)
    f=Flow()
    v,a,b,gaps,r,cert=certificate(G,S,Q,k,f)
    x,p,y,pi=cert
    F=Flow()
    test=2*r+1
    c,q=cut(G,S,Q*test,k,F)
    assert test*v+a<=c<=test*v+b
    raw=[restore(z)for z in x+p+y]
    bill0,delta=measure(g,s,T,h*test,raw)
    cost=old-v-offset
    assert bill0+k*delta==test*cost-a
    print(t,k,len(S),cost,a,b,gaps,k*changes(S,p[0],p[-1]),N*cost-a,f.arc_visits,F.arc_visits,flush=True)
    print('graph',t,k,json.dumps([h,L,U,cert]))
if __name__=='__main__':
    for args in traces():
        if args[1]=='cycle':
            for k in [1,1000,100000]:pinned(*args,k)
