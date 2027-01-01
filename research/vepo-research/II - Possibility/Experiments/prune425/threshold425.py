from trim425 import *

def check(ts,curves,opt,out,h):
    ids,ds,rest=domains(ts,curves,opt,out,h,100,(5,6,7,8))
    L=Lim()
    j,layers=linked(ds,opt,rest,40,h,L)
    print("reach",h,j,dict(L))
    return j==40
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    print("threshold",threshold419(280,290,lambda h:check(ts,curves,opt,out,h)))
