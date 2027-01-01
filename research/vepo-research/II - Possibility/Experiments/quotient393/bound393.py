from quotient393 import *
def compress(M,H,w):
    N=graph(M,H,w)
    unique={n:m for m,n in zip(M,N)}
    T=sorted(unique.values())
    return T,graph(T,H,w)
def maximum(A,w):
    best=[];full=(1<<len(A))-1
    def visit(P,path):
        nonlocal best
        if len(path)>len(best):best=path
        if P.bit_count()+len(path)<=len(best):return
        order=[];k=0;pool=P
        while pool:
            k+=1;active=pool
            while active:
                w.charge("color",1)
                v=(active&-active).bit_length()-1
                order.append((k,v))
                pool^=1<<v
                active&=A[v]&pool
        for k,v in reversed(order):
            if len(path)+k<=len(best):break
            visit(P&~A[v],path+[v])
            P^=1<<v
    visit(full,[])
    assert all(i==j or not A[i]>>j&1 for i in best for j in best)
    return best
def longest(N,cap,w):
    full=(1<<len(N))-1;best=[]
    def visit(path,ext,allowed):
        nonlocal best
        w.charge('calls',1,2000000)
        if len(path)>len(best):
            best=path
            print("path",len(best),best,flush=True)
        if not ext or len(best)==cap:return
        while ext:
            v=(ext&-ext).bit_length()-1
            ext^=1<<v
            visit(path+[v],allowed&N[v]&~(1<<v),allowed&~N[v])
            if len(best)==cap:return
    try:visit([],full,full)
    except OverflowError:print('incomplete',w)
    assert all(bool(N[i]>>j&1)==(abs(a-b)<=1) for a,i in enumerate(best)for b,j in enumerate(best))
    return best
if __name__=='__main__':
    M=sorted(masses());w=Work();H,_,_=coordinates(M,targets(),w)
    T,A=compress(M,H,w)
    best=maximum(A,w);print("alpha",len(best),[T[i]for i in best],w)
    long=longest(A,len(best)*2,w)
    print("induced",len(long),[T[i]for i in long],w)
