from compare import *
D=(L&-L)|(T&-T)
assert full(0,D,84) is None
x,s=full(0,D,85)
print(D,x.bit_count(),math.prod(m.bit_count() for m in s.values()))
