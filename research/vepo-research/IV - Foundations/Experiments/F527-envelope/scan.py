from math import log,cos,sin,pi
def mean(c,r,L=128):
    t=(1-c)/r
    def cost(w):
        a=1+t*w
        b=a*c+r*(w+t)
        return log(min(max(abs(a),abs(b)),(abs(7*b-3*a)+abs(7*b+a))/12))
    return -sum(cost(complex(cos(pi*(j+.5)/L),sin(pi*(j+.5)/L))) for j in range(L))/L
units=33*36*128
assert units==152064
print(sorted([(mean(c/10,r/10),c,r) for c in range(-5,28) for r in range(1,37) if abs(c-10)<r],reverse=True)[:8])
print(units)
