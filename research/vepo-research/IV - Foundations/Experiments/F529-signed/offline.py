from math import comb
# All coefficients integral. Rows encode powers of r after homogenizing by
# (1+r)^12. Columns encode angular variable a=cos(theta) on [-1,1].
# Column degree 6. Store actual Bernstein values up to common factors.
units=20200+100*1000+20000
assert units<160000
b=[0,0,-8,33,0,33,-8]
# 200(1+.005q-.04q²) with q=z+1/z-2. central 200-2-48.
b[4]=150
def plus(a,b):
    return [u+v for u,v in zip(a,b)]
def mul(a,x):
    return [u*x for u in a]
T=[[1]+[0]*6,[0,1]+[0]*5]
for _ in range(2,5):
    T.append(plus([0]+mul(T[-1][:6],2),mul(T[-2],-1)))
V=[[0]*7 for i in range(13)]
for i in range(2,7):
    for j in range(2,7):
        V[i+j]=plus(V[i+j],mul(T[abs(i-j)],b[i]*b[j]))
def net(energy):
    # 1.183 = 1183/1000.
    if energy:
        w=[[0]*7 for _ in range(13)]
        for j in range(7):
            for i in range(7-j):
                w[j+2*i][j]+=comb(6,j)*comb(6-j,i)*(-2)**j*8**i
        p,q=200**2*1183**12,1000**12*7**6
    else:
        w=[[comb(12,i)*2**i]+[0]*6 for i in range(13)]
        p,q=200**2,3**12
    # convert a=(v-w)/(v+w), then scale by factorials to clear binomials
    out=[]
    for i in range(13):
        row=plus(mul(w[i],p),mul(V[i],-q))
        z=[0]*7
        for j,c in enumerate(row):
            for k in range(j+1):
                for l in range(7-j):
                    z[k+l]+=c*comb(j,k)*(-1)**(j-k)*comb(6-j,l)
        out.append([x*(479001600//comb(12,i))*(720//comb(6,j)) for j,x in enumerate(z)])
    return out
def split(a):
    left,right=[],[]
    for n in range(len(a)):
        left.append(mul(a[0],2**(len(a)-1)))
        right.append(mul(a[-1],2**(len(a)-1)))
        a=[plus(x,y) for x,y in zip(a,a[1:])]
    return left,right[::-1]
count=0
def check(a,energy,x0=0,x1=2**20,y0=0,y1=2**20,depth=0):
    global count
    assert count<100
    count+=1
    if min(map(min,a))>=0:
        for i,x in ((0,x0),(-1,x1)):
            for j,y in ((0,y0),(-1,y1)):
                if a[i][j]==0:
                    assert not energy and (x,y)==(2**19,2**20)
                    assert a[i][1 if j==0 else -2]>0
        return
    assert depth<35
    if depth%2==0:
        L,R=split(a)
        mid=(x0+x1)//2
        check(L,energy,x0,mid,y0,y1,depth+1)
        check(R,energy,mid,x1,y0,y1,depth+1)
    else:
        L,R=split(list(zip(*a)))
        mid=(y0+y1)//2
        check(list(zip(*L)),energy,x0,x1,y0,mid,depth+1)
        check(list(zip(*R)),energy,x0,x1,mid,y1,depth+1)
for mode in (False,True):
    check(net(mode),mode)
    print(mode,count)
print("units",units)
