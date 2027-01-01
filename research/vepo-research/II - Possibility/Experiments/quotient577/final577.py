from fixed577 import *
def compile_dd(tab,order,mode):
    nodes={}
    def visit(i,s):
        if i==len(order):
            d,m=tab[s]
            if mode==0:return (0,0,-1-d)
            return (d,m if mode==2 else 0,0)
        j=order[i]
        a,b,left=visit(i+1,s)
        d,m,right=visit(i+1,s|1<<j)
        if (a,b,left)==(d,m,right):return a,b,left
        k=nodes.setdefault((j,left,right,d-a,m^b),len(nodes)+1)
        return a,b,k
    start=visit(0,0)
    return start,[None]+list(nodes)
def check(dd,s):
    (d,m,i),nodes=dd
    while i>0:
        j,left,right,u,l=nodes[i]
        if s>>j&1:d+=u;m^=l;i=right
        else:i=left
    return (d-1-i,m) if i<0 else (d,m)
def main():
    B=tables()
    H,tab=B[0]
    w=Work()
    for mode in [1,2]:
        (count,O),_=solve(tab,mode,9,w)
        A=[]
        for Y,T in B:
            order=[i for i in O if i>=0] if Y==H else [0]
            dd=compile_dd(T,order,mode)
            for s,(d,m) in T.items():
                assert check(dd,s)==(d,m if mode==2 else 0)
            A.append(len(dd[1])-1)
        assert sum(A)==count
        print('verified',mode,count,A)
    for i,j in enumerate(H):
        print('closure',j,[k for l,k in enumerate(H) if tab[1<<i]==tab[1<<i|1<<l]])
    for s in tab:
        closure=sum(1<<j for j in range(len(H)) if tab[s]==tab[s|1<<j])
        single=0
        for i in range(len(H)):
            if s>>i&1:single|=sum(1<<j for j in range(len(H)) if tab[1<<i]==tab[1<<i|1<<j])
        if closure!=single:
            print('nonbinary',s,closure,single)
            break
    else:print('closure by singles')
if __name__=='__main__':main()
