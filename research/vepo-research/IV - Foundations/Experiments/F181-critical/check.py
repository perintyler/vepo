from itertools import product
arcs=[]
for mask in product(range(2),repeat=6):
    row=[]
    for v in (0,1):
        m=mask+(v,) # 1 is still unknown
        weight=m[3]
        for a,b in [(4,6),(2,5),(0,1)]:
            weight*=9-3**(m[a]+m[b])
        j=sum(x<<i for i,x in enumerate(reversed(m[1:])))
        row.append((j,weight))
    arcs.append(row)
def test(bound):
    global units
    p=[0]*64
    for _ in range(64):
        units+=128
        q=[max(0,max(w-bound+p[j] for j,w in row)) for row in arcs]
        if q==p:return True
        p=q
    return False
units=0
l,r=-1,729
while r-l>1:
    b=(l+r)//2
    if test(b):r=b
    else:l=b
print('upper',r,'of 729','units',units)
