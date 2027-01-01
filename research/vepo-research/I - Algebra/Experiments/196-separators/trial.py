from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
from prefixes import optimize, improve, Prefixes
from progress import Ideals
from random import Random
from separators import choose,components
m,z,flips=improve(d,a,m)
for width in range(4,14):
    v,b,s,q=choose(d,a,m,minimum=1<<(20-width))
    blocks=components(d,sum(1<<i for i in b))
    print(width,v,len(b)+1,len(blocks),q,flush=True)
