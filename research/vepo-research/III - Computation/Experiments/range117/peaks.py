from test import *
jump={}
for key,r in table.items():
    for j in range(1,len(r)):
        if r[j]<inf and r[j]>r[j-1]+1:
            interior=any(x<inf for x in r[j+1:])
            jump.setdefault(interior,(key,r))
print(jump)
