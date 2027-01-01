from math import sqrt,log,fsum
used=0
def charge(n):
    global used
    assert used+n<=150000
    used+=n
def test(n,v,price):
    # t=1, sorted from deepest to shallowest
    x=[sqrt(1/price+(1-1/price)*(n-1-i+v)/n) for i in range(n)]
    y0=1/(n*n*price**2)
    parent={}
    y=dict(enumerate(x))
    def build(a):
        if len(a)==1:return a[0]
        charge(2*len(a))
        weight=sum(((len(a)-j)//2)/x[i] for j,i in enumerate(a))
        i,j=build(a[::2]),build(a[1::2])
        index=len(y)
        y[index]=1/(price*weight)
        assert y[index]<min(y[i],y[j])
        parent[i]=parent[j]=index
        return index
    root=build(list(range(n)))
    assert y0<y[root]
    charge(4*n)
    work=log(y[root]/y0)+sum(log(y[i]/y[j]) for i,j in parent.items())
    pred=fsum(log(u) for u in x)-sum(log(y[j]) for j in range(n,len(y)))-log(y0)
    assert abs(work-pred)<1e-8
    # conditional on reaching y0, each active vertex sends hit probability
    # divided by the coordinate of its parent, updating only ancestors
    prob=[0.]*(2*n-1)
    def value(i):
        return prob[i]/y[i]
    sibling={}
    for j in range(n,len(y)):
        sibling[j]=[]
    for i,j in parent.items(): sibling[j].append(i)
    increments=[]
    for leaf in range(n):
        old=value(root)
        prob[leaf]=1.
        i=leaf
        while i!=root:
            charge(1)
            i=parent[i]
            a,b=sibling[i]
            s,t=y[i]*value(a),y[i]*value(b)
            prob[i]=s+t-s*t
        increments.append(x[leaf]*(value(root)-old))
    loss=(1-fsum(increments)/n)*price
    assert -1e-4<=loss<=1-1/n+1e-4
    return loss,work/n-log(price),sum(log(1/(price*y[j])) for j in range(n,len(y)))/n
for n in (8,32,128,512):
    for tau in (1e3,1e5,1e6):
        rows=[test(n,v,tau) for v in (.2,.8)]
        print(n,int(tau),*[round(sum(c)/len(rows),7) for c in zip(*rows)])
print("charged",used)
