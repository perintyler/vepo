import math
a,d=143,187
def rate(l,v):
    if l==0:return 0.
    z=1-1/(1/(-math.expm1(-l*a))+2/(-math.expm1(-l*d)))
    return (-l*v-math.log(z))/math.log(2)
for v in (0,12,32,48,2431/43):
    q,l=max((rate(j/1e6,v),j/1e6) for j in range(200001))
    print(v,q,l,64*q,96*q)

