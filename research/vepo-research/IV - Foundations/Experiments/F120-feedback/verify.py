from math import log,sqrt
used=0
def h(x):
    return -log((1+8*x)/9),-log((1+2*x)/3),-log((5+4*x*x)/9)
def fit(a,b,c,v):
    global used
    assert used+44<=60000
    used+=44
    lo,hi=0.,1.
    for _ in range(44):
        x=(lo+hi)/2
        mean=a*8*x/(1+8*x)+b*2*x/(1+2*x)+c*8*x*x/(5+4*x*x)
        if mean>v:hi=x
        else:lo=x
    q,r,s=h(x)
    return a*q+b*r+c*s+v*log(x),x
def data(v):
    a,x=fit(.75,.25,0,v)
    b,y=fit(.5,0,.5,v)
    e,_=fit(.875,0,0,v)
    gain=(2*h(sqrt(x*y))[0]-h(x)[0]-h(y)[0])/4
    return a-b,(a,b,e,(a+b)/2+gain,x,y)
lo,hi=.001,.85
for _ in range(25):
    v=(lo+hi)/2
    if data(v)[0]>0:lo=v
    else:hi=v
for z in [v,round(v,2),round(v,3),.25,.5,.75,.8]:
    print(z,data(z))
print('charged',used)
