from span import *
for tag,f,M,p in series():
 C,w=f.old.most_common(1)[0]
 C&=M
 z=min(f.cost(M^C^j)-f.cost(M^C) for j in bits(C))
 print(tag,w,z)
 assert z>=w
