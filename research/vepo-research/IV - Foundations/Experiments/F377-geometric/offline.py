from fractions import Fraction as F
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def height(m):
    k=0
    while m>1:
        m=(m-1).bit_length()
        k+=1
    return k
def tail(m,i):
    return (1<<(m-i))-1

def schedule(m,R):
    H=height(m)
    h=H+1
    charge(2*m+h)
    W=sum(tail(m,i) for i in range(m-1))
    c=F(W,R-h)
    t=sum(tail(m,i)>=c for i in range(m-1))
    assert sum(F(tail(m,i),1)/c for i in range(t))<=R-h
    x=0
    rounds=0
    while t+x<m-1:
        b=min(1<<min(x,m.bit_length()),m-1-t-x)
        assert b*tail(m,t+x)<=c
        x+=b
        rounds+=1
    assert rounds<=h
    return rounds,F(W,(1<<m)-1),R*c/W-1
for m in (16,32,64,128,256,512,1024,2048,4096):
    for R in [m.bit_length()+8,m,2*m]:
        k=(2*R-1).bit_length()
        assert m>=2*k+2
        t,W,e=schedule(m,R)
        if R==m:print('tail',m,height(m),t,round(float(W),6),round(float(e),6))

# Minimum expected sum of probes with h batches. Integer mass, no mixing needed.
N=384
D=[0,0]+[None]*(N-1)
for h in range(1,7):
    charge(N*(N+1)//2)
    D=[0,0]+[min(b*((1<<s)-1)+D[s-b] for b in range(1,s) if D[s-b]!=None)
             for s in range(2,N+1)]
    print('minimum mean',h,[round(D[j]/((1<<j)-1),6) for j in (16,64,192,384)])
print('units with replay',2*units)
