from cert678 import *
a,g,n,c=context()
b=inputs()[1]['B']
w=Work()
P=predicates(a,b,*cached(),w)[0]
check(a,P,n,c,w)
print("work",dict(w))
