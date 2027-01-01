from auto613 import *
def run(t,exact=True,limit=40,reverse=False):
    V,C,D,L,N=inputs()
    w=Work()
    Q,A=project(V,C,D,w,exact,limit)
    Z={abs(t) for r in Q for t in r}|{offset+j for j in D}
    M={j:(offset+j,TRUE) for j in D}
    v=Work()
    try:
        n=fiber(Z,list(Q)+[(t,)],M,True,v,reverse=reverse)
        print("split",t,n,log2(n))
        return n
    finally:print('work',dict(w),dict(v))
if __name__=='__main__':
    print('total',run(-11140)+run(11140))
