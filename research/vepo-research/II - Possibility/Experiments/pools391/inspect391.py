from larger390 import *
V,C,rep,R,L=data()
B=targets()
for j,b in enumerate(B):
    print('support',j,sorted(b))
    for c in R:
        if len(set(map(abs,c))&b)>=2:print(c)
print('incident')
for v in [1599,1600,1601,1602,1603,1604,1605,1606,1607,1609,1611]:
    print(v,[c for c in R if -v in c])
