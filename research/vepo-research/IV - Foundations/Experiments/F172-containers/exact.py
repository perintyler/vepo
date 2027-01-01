from math import comb
from itertools import product
units=0
def ball(k,r):
    global units
    units+=r+1
    assert units<240000
    a=s=1
    for i in range(1,r+1):
        a=a*(k-i+1)//i
        s+=a
    return s
def frac(k,c):
    r=ball(k,c-1).bit_length()-1
    return ball(k,r)*ball(k,k//3)/2**k
for c,k in enumerate((32,832,1920,3072,4160,5248,7000,8500),1):
    r=ball(k,c-1).bit_length()-1
    assert 8*ball(k,r)*ball(k,k//3)<2**k
    print("checked",c,k,r,frac(k,c))
for k in (1500,1600,1800,2000,2100,2200,2400,2500,3000,3200):
    print('triple',k,frac(k,3))
for x,y,z in product(range(8),repeat=3):
    units+=1
    assert (x^y).bit_count()+(y^z).bit_count()+(z^x).bit_count()<=6
for x,y,t in product(range(8),repeat=3):
    units+=1
    if not ((x^t)&(y^t)):assert (x^t).bit_count()+(y^t).bit_count()==(x^y).bit_count()
print('units',units)
