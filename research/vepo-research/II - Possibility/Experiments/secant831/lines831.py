from secant831 import maximize,Budget
from random import Random
rng=Random(831)
charged=0
def check(radius,lines,orientation):
    global charged
    charged+=len(lines)*(2*radius+1)
    assert charged<=2000000
    def evaluate(lam):
        value,sign=min((a+lam*b,orientation*b) for a,b in lines)
        return value,orientation*sign,None
    w=Budget()
    val,lam,_=maximize(radius,evaluate,w)
    assert evaluate(lam)[0]==val==max(evaluate(j)[0] for j in range(-radius,radius+1))
    return dict(w)
for r in range(1,31):
    for j in range(60):
        lines=[(rng.randint(-60,60),rng.randint(-r,r)) for _ in range(rng.randint(1,15))]
        for sign in [-1,1]:check(r,lines,sign)
for n in (10,20,40,80):
    lines=[(n,-1)]+[(n-3**(n-i)*(i+1),3**(n-i)-1) for i in range(n)]
    print(n,check(n,lines,1),check(n,lines,-1))
print('grid',charged)
