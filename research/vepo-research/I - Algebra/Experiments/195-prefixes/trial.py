from input import *
from broadcast import longest,split,compact,Broadcast
a=longest(d)
m,t=split(d,a)
from prefixes import optimize
print(optimize(d,a,m))
