from factor195 import *
t,p,rr=next(inputs())
size=29201850157265588224
h=1<<75
hist,e,stats=factor(p,h)
print(stats,W)
print(hist)
print(sum(hist.values()),hist[0],max(hist),sum(i*v for i,v in hist.items())/size**2)
assert sum(hist.values())==size**2 and hist[0]==size
for x,y,r,*_ in rr:
    assert e(x,y)==r[3]
    print(x,y,e(x,y))
