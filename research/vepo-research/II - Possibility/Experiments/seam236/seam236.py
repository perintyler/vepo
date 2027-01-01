from dual236 import *

def trial(t,kind,g,s,T,h,B,w,k):
    h=h[:len(B)]
    old,A=linear(g,T,h,w)
    L,U=signs(g,A)
    G,S,Q,restore,off=fix(g,s,A,L,U)
    f=Flow()
    v,p,orig=cycle(G,S,Q,k,f)
    V=[cut(G,S,Q*j,k,f)[0]-v*j for j in range(1,4)]
    print('direct',t,k,V,flush=True)
    if k!=100000 or t not in ['604','513','144','240']:return
    for r in (1,2,4,8):
        val,path,price=middle(G,S,Q*(2*r),k,f)
        for label,pi in [('zero',[0]*len(S)),('open',price)]:
            res=gap(G,S,Q,k,f,v,p,r,pi)
            print(t,r,label,val-2*r*v,res[:2]if res else None,f.arc_visits,flush=True)
            if res and not res[0]:
                _,a,x,y=res
                z=[restore(b)for b in x+p+y]
                b,d=measure(g,s,T,h*(2*r+1),z)
                assert b+k*d==(2*r+1)*(old-off-v)-a
                print('exact',t,old-off-v,a,N*(old-off-v)-a)
                print('graph',t,json.dumps([h,L,U,pi,x,p,y]))
                return
    print('unresolved',t)

if __name__=='__main__':
    for args in traces():
        if args[1]=='cycle':
            for k in [1,1000,100000]:trial(*args,k)
