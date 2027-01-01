from period235 import *

def certificate(g,s,A,k,f):
    value,p,pi=cycle(g,s,A,k,f)
    npi=[-x for x in pi]
    seam=k*changes(s,p[-1],p[0])
    gaps=[]
    for r in [1,2,4,8]:
        H=A*r
        l,_=adjust(g,s,H,k,f,end=npi)
        u,_=adjust(g,s,H,k,f,start=pi)
        m,x=adjust(g,s,H,k,f,end=anchor(s,k,p[0]))
        z,y=adjust(g,s,H,k,f,start=anchor(s,k,p[-1]))
        m-=k*changes(s,p[0],0)
        z-=k*changes(s,p[-1],0)
        lower=m+z+seam
        upper=l+u
        gaps.append(upper-lower)
        assert lower<=upper
        assert evaluate(s,H+A+H,k,x+p+y)==lower+value
        if lower==upper:break
    return value,lower-2*r*value,upper-2*r*value,gaps,r,[x,p,y,pi]

def job(t,kind,g,s,T,h,B,w,k):
    h=h[:len(B)]
    old,A=linear(g,T,h,w)
    f=Flow()
    v,a,b,gaps,r,cert=certificate(g,s,A,k,f)
    x,p,y,pi=cert
    F=Flow()
    test=2*r+1
    c,q=cut(g,s,A*test,k,F)
    assert test*v+a<=c<=test*v+b
    raw=x+p+y
    bill0,delta=measure(g,s,T,h*test,raw)
    assert test*old-bill0-k*delta==test*v+a
    print(t,k,len(A),old-v,a,b,gaps,k*changes(s,p[0],p[-1]),N*(old-v)-a,f.arc_visits,F.arc_visits,flush=True)
    print('graph',t,k,json.dumps([h,cert]))
if __name__=='__main__':
    for args in traces():
        if args[1]=='cycle':
            for k in [1,1000,100000]:job(*args,k)
