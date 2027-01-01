from radius import bounded
from random import Random
r=Random(1616)
found=set()
def compare(n,E):
    def run(L):
        signs=[]
        def audit(v,c,*args):signs.append((v,1 if c>=0 else -1))
        _,cut,_,_=bounded(n,E,L,audit=audit)
        return sum(E[i][-1] for i in cut),signs
    a,b=run(6),run(n)
    if a!=b:
        tag=(a[0]>b[0])-(a[0]<b[0])
        if tag not in found:
            print(tag,E,a,b)
            found.add(tag)
compare(9,[(i,i+1,2,int(i==7)) for i in range(8)])
for i in range(999):
    path=[1]+r.sample(range(2,10),8)
    E=[(*sorted([a,b]),4,int(k==7)) for k,(a,b) in enumerate(zip(path,path[1:]))]
    E.extend([(0,1,7,1),(1,10,7,1)])
    E.extend([(*sorted(r.sample([0,10,*path[6:]],2)),1,r.randrange(1,3)) for _ in range(3)])
    compare(11,E)
    if len(found)==3:break
print(i+2,'cases')
