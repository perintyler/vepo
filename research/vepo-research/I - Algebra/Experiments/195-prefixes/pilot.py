from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
def assess(a,m):
    z=Broadcast(d,a,m)
    pairs=[tuple(len(p[1]) for p in row) for _,row in z.windows]
    print(len(pairs),sum(x*y for x,y in pairs),sum(1<<((x-1).bit_length()+(y-1).bit_length()) for x,y in pairs))
assess(a,m)
assess(*compact(d,a,m)[:2])
