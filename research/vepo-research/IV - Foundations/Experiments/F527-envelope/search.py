from math import pi,cos,sin,log
# Real disk coefficients in thousandths, constant terms fixed.
L=128
units=8*12*9*L
assert units==110592
# disk from c=2.4 r=1.7 gives t=-14/17, b'=1.7-2.4*(14/17)
v=[-824,0,0,0,0,0,-276,0,0,0,0,0]
t=[complex(cos(pi*(i+.5)/L),sin(pi*(i+.5)/L)) for i in range(L)]
p=[[z**j for j in range(1,7)] for z in t]
def score():
    s=0
    for row in p:
        a=1+sum(x*y for x,y in zip(v,row))/1000
        b=1+sum(x*y for x,y in zip(v[6:],row))/1000
        s+=log(min(max(abs(a),abs(b)),(abs(7*b-3*a)+abs(7*b+a))/12))
    return s/L
for step in [100,60,40,25,15,10,5,2]:
    for j in [1,7,2,8,3,9,4,10,5,11,0,6]:
        old=v[j]
        scores=[]
        for k in range(-4,5):
            v[j]=old+k*step
            scores.append((score(),v[j]))
        result,v[j]=min(scores)
    print(result,v)
print('units',units)
