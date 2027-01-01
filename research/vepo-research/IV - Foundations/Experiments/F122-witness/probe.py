from math import log
def h(x):return -log((1+8*x)/9),-log((1+2*x)/3),-log((5+4*x*x)/9)
for q,j,k in [(.95,8,4),(.97,13,7),(.98,20,10),(.96,10,6)]:
    x,y=q**j,q**k
    z=q**((j+k)//2)
    print(q,j,k, .5*h(z)[0]+sum(h(x)[:2])/8+h(y)[2]/4+.775*log(z))
