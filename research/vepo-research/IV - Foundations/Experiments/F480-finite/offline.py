from itertools import combinations_with_replacement,product
from collections import Counter
units=0
def charge():
    global units
    assert units<750000
    units+=1
types='OIJH'
active={'O':(0,0,0),'I':(1,0,1),'J':(0,1,1),'H':(1,1,1)}
def group(s):
    return (s.count('I')%3,s.count('J')%3)+tuple(int(len(set(bits))>1) for bits in zip(*(active[t] for t in s)))
def add(a,b):
    x,y,*z=(i+j for i,j in zip(a,b))
    return (x%3,y%3,*z)
normal=[''.join(g) for g in combinations_with_replacement('OIJ',3)]
repeat=['H'+''.join(g) for g in combinations_with_replacement('OIJ',2)]
def minimal(entries):
    out={}
    for k in entries:
        charge()
        if not any(j!=k and j[:2]==k[:2] and all(x<=y for x,y in zip(j[2:],k[2:])) for j in entries):
            out[k]=entries[k]
    return out
front=chains={(0,0,0,0,0):()}
for depth in range(10):
    nxt=front.copy()
    for x in front:
        for g in normal:
            charge()
            nxt.setdefault(add(x,group(g)),front[x]+(g,))
    nxt=minimal(nxt)
    print('ordinary',depth+1,len(nxt))
    if nxt.keys()==front.keys():break
    front=nxt
else:raise AssertionError
def solve(r,front):
 for step in range(r):
    nxt={}
    for x in front:
        for g in repeat:
            charge()
            nxt.setdefault(add(x,group(g)),front[x]+(g,))
    front=minimal(nxt)
 profiles={}
 for (i,j,v,u,w),names in front.items():
    for s in range(3):
        charge()
        a,b,c=(int(t%3!=0) for t in (s,s+r+i,s+r+i+j))
        price=tuple((5*t+2)//3 for t in (v,u,w))+(a,b,c)
        profiles.setdefault(price,(s,names))
 good={k:v for k,v in profiles.items() if not any(h!=k and all(i<=j for i,j in zip(h,k)) for h in profiles)}
 return good

for r in (1,2,3):
    best=solve(r,front)
    print('r',r,'Pareto',len(best))
    for p,v in sorted(best.items()):print(p,v)
    for a in range(1,50):
        for b in range(1,50-a):
            c=50-a-b
            vals=[]
            for i,j,k,x,y,z in best:
                charge()
                vals.append(3*(i*a*b+j*b*c+k*a*c)+50*(a*x+b*y+c*z))
            g=(5*r+2)//3
            value=min(3*g*b*c,3*g*a*b+(0 if r==3 else 50*min(b,a+c)))
            assert value==min(vals),(r,a,b,c,min(vals),value)
print('units incl replay',2*units)
