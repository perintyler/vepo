from ranks import U,tick,charged
charged['guard']=50098
def ceil(x,y):
    return -(-x//y)
def check(t,k,n):
    tick("test")
    H=1<<(t-1)
    A,B,C=[U(t-1,j) for j in (k,k-1,k-2)]
    a=min(n,U(t,k),2*H-(k-1)*n)
    b=n-a
    D=(k-1)*n+a-H
    low=max(0,a-A,n-B,ceil(D,k),ceil(D-a,k-1),ceil(D-B,k-2),ceil(D-A,k-1))
    high=min(C,n,(H-max(0,a-A))//(k-2),(H+b)//(k-1),B+b)
    small=max(0,a-A,n-B,ceil(D,k),ceil(D-a,k-1),ceil(D-A,k-1))
    if b==0 and low>high and small>min(B,high):
        print("FAIL",t,k,n,a,b,H,A,B,C,low,high,charged.total()-50000)
        raise SystemExit
for t in range(2,50):
    for k in range(3,t+2):
        top=U(t,k-1)
        for n in {top,U(t,k),(1<<t)//k,top-1,top//2}:
            if 0<n<=top:
                check(t,k,n)
print(charged,charged.total()-50000)
