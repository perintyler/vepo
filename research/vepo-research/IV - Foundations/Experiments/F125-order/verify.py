from fractions import Fraction as F
from math import factorial,prod
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
def falling(x,k):return prod(x-j for j in range(k))
def table(n,q,k,nodes):
    charge(8*(k+1)**3)
    r=k//2
    top=F(1,100)*(q/n)**r
    bottom=0
    if k%2:
        top*=q
        bottom=top*((1-q)/q)**k
    matrix=[[F(falling(x,d)) for x in nodes]+[falling(n,d)*(q**d-top)-bottom*(d==0)]
            for d in range(k+1)]
    for i in range(k+1):
        u=matrix[i][i]
        matrix[i]=[x/u for x in matrix[i]]
        for j in range(k+1):
            if j!=i:
                a=matrix[j][i]
                matrix[j]=[x-a*y for x,y in zip(matrix[j],matrix[i])]
    probs=[row[-1] for row in matrix]
    if min(probs)<0:return False
    for d in range(k+1):
        assert sum(p*falling(x,d) for p,x in zip(probs,nodes))+top*falling(n,d)+bottom*(d==0)==falling(n,d)*q**d
    print('order',k,'q',q,'offsets',[x-int(n*q) for x in nodes],'all kill',top)
    return True
n=65536
for k in (3,4,5,6,7):
    q=F(1,16)
    for step in (32,40,48,56,64,72,80,88,96,104):
        nodes=[4096+(2*i-k)*step//2 for i in range(k+1)]
        if table(n,q,k,nodes):break
    else:print('miss',k)
print('charged',used)
