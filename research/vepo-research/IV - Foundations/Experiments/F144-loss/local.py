from math import exp
def loss(l):
    v=exp(-l)
    t=v*(1+l)
    return l*((1-v)*t*t+v*(1-t)**2)/(2*t*(1-t))
assert 1001<2000
print(max((loss(j/100),j/100) for j in range(1,1001)))
