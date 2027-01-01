"""Counts and first two raw cardinality moments, no random sampling."""
from fractions import Fraction as Q
from math import comb
from itertools import product

if not __debug__: raise RuntimeError
count=0
def check(condition):
    global count
    assert count<100000
    count+=1
    assert condition

def add(x,y):
    return tuple(i+j for i,j in zip(x,y))
def sub(x,y):
    return tuple(i-j for i,j in zip(x,y))
def mul(x,y):
    a,b,c=x
    d,e,f=y
    return a*d,b*d+a*e,c*d+2*b*e+a*f
zero=(0,0,0)
unit=(1,0,0)
def power(x,n):
    if n==0: return unit
    y=power(mul(x,x),n//2)
    return mul(y,x) if n%2 else y
def atom(k,w=1):
    return w,k*w,k*k*w
def gadget(changed,t):
    if not t: return unit
    if t==1: return (9,12,20) if changed else (8,10,16)
    return power((2,1,1),4)
def sector(cliques,m,changed,t):
    p=unit
    for n in cliques:
        u=zero
        for k in range(min(n,t)+1):
            u=add(u,atom(k,comb(n,k)))
        p=mul(p,u)
    return mul(power(p,m),gadget(changed,t))

def joined(m,b,change):
    by_budget=[]
    for j,cliques in enumerate(((1,5,5),(2,2,7))):
        row=[sector(cliques,m,j==change,t) for t in range(b+1)]
        by_budget.append([unit]+[sub(y,x) for x,y in zip(row,row[1:])])
    active=sub(power((2,1,1),32*m),unit)
    all_sets=zero
    for x,y in product(range(b+1),repeat=2):
        for g in range(min(b-x-y,b-1)+1):
            check(True)
            p=mul(by_budget[0][x],by_budget[1][y])
            all_sets=add(all_sets,mul(p,mul(atom(0,comb(b-1,g)),power(active,g))))
    return all_sets

def stats(v):
    z,a,b=v
    mean=Q(a,z)
    return mean,Q(b,z)-mean**2

# Exact enumeration within components, combined via the maximum required colors.
for cliques in ((1,5,5),(2,2,7)):
    for change in (0,1):
        parts=[zero]*8
        paths=[zero]*3
        for mask in range(1<<11):
            check(True)
            cursor=need=0
            for n in cliques:
                need=max(need,((mask>>cursor)&((1<<n)-1)).bit_count())
                cursor+=n
            parts[need]=add(parts[need],atom(mask.bit_count()))
        for path in range(16):
            check(True)
            need=0 if not path else 2 if path & (path>>1) & (5 if change else 7) else 1
            paths[need]=add(paths[need],atom(path.bit_count()))
        for t in range(8):
            total=zero
            for u,v in product(parts[:t+1],paths[:t+1]):
                check(True)
                total=add(total,mul(u,v))
            check(total==sector(cliques,1,change,t))
for m in (1,4,32,64,256,512):
    for b in (1,2,4):
        raw=[joined(m,b,i) for i in (-1,0,1)]
        stats0,left,right=map(stats,raw)
        check(raw[1][0]==raw[2][0] if b==1 else True)
        check(all(raw[i][1]>=raw[0][1] for i in (1,2)))
        if m>=64:
            check(left[0]<stats0[0]<right[0])
        if m==512 and b==1:
            check(stats0[1]>Q(m*m,2305))
        print(m,b,'shifts',round(float(left[0]-stats0[0]),6),round(float(right[0]-stats0[0]),6),
              'variance/n',round(float(stats0[1]/((22+32*(b-1))*m+8)),6))
print("checks",count)
m=16384
mean,var=stats(joined(m,1,-1))
check(var>Q(22*m+8,4))
print("large",m,"variance/n",float(var/(22*m+8)))
print("aggregate",count)
