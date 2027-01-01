from fixed244 import *
D=[list(range(12))]*47
for a,b in permutations(range(12),2):
    assert parse(bytes([13+12*a+b]),D)==([b]*47,a,1)
for a in range(12):
    for n in range(48):
        for X in [[(a+1)%12]*n+[a]*(47-n), [(a+1+i)%12 for i in range(n)]+[a]*(47-n)]:
            h=plan(X,D)
            assert parse(h,D)==(X,None,len(h))
print('ordered pairs',132,'recipes',12*48*2)
