from parts537 import *
def fixed(C,order,pins,w):
    forced,R=simplify(C,pins,w)
    ids=set(map(abs,forced))
    return forced,R,[i for i in order if i not in ids]
def choose(C,order):
    w=Work()
    I=compile_index(set(order),C,order,w)
    freq=Counter(t for t,_,_ in I[2].nodes[1:])
    print('levels',[(order[i],i,k) for i,k in freq.most_common(7)])
    return order[freq.most_common(1)[0][0]]
def run2():
    _,sizes,L=data()
    for j in first:
        path,pinned,C,o=L[j]
        v=choose(C,o)
        total=0
        for t in [v,-v]:
            w,u=Work(),Work()
            try:
                P,R,o2=fixed(C,o,(t,),w)
                I=compile_index(set(o2),R,o2,w)
                n=I[0]
                if n:z=outside(R,o2,I,u)
                print('done',j,t,w['apply'],dict(u))
                total+=n
            except OverflowError as e:print('abort',j,t,e,dict(w),dict(u))
            finally:
                if 'I' in locals():del I
        print('ok',j,total==sizes[j])
if __name__=='__main__':run2()
