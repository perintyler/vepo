from math import log,comb
from fractions import Fraction as F
from itertools import combinations
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def entropy(row):
    return -sum(x*log(x) for x in row if x)

def upper(p):
    assert 0<p<=1
    tail=1-p
    z=F(1)
    out=F(0)
    for k in range(1,129):
        charge(1)
        z*=tail
        out+=z/k
    return out+z*tail/(129*p)

def integral():
    B=8
    ub=F(0)
    for i in range(B):
        t=F(2*i+1,2*B)
        v=F(3*i*i+3*i+1,3*B**2)
        probs=(1-2*t/3+v/9,(4*t-2*v)/9,(2*t+v)/9)
        assert sum(probs)==1
        ub+=sum(p*upper(p) for p in probs)/B
    lb=1-upper(F(1,2))/3
    assert ub<F(745,1000)<F(768,1000)<lb
    print('rational certificate',float(ub),float(lb))
integral()
for m in (2,4,8,12,16,24):
    n=m*3
    den=comb(n-1,2)
    table=[[0]*3 for _ in range(n)]
    rank=[[0]*3 for _ in range(n)]
    for group in combinations(range(n),3):
        charge(4)
        labels={}
        rest=[]
        used=set()
        for j,i in enumerate(group):
            rank[i][j]+=1
            if i%3 in used:
                rest.append(i)
            else:
                labels[i]=i%3
                used.add(i%3)
        for i in rest:
            c=next((i+offset)%3 for offset in (1,2) if (i+offset)%3 not in used)
            labels[i]=c
            used.add(c)
        assert used==set(range(3))
        for i,c in labels.items(): table[i][(c-i)%3]+=1
    for i,row in enumerate(table):
        a=i//3
        assert row==[comb(n-a-1,2),a*m+a*(m-a-1),a*m+comb(a,2)]
        assert sum(row)==den
    avg=lambda rows:sum(entropy([x/den for x in row]) for row in rows)/n
    print(n,round(avg(table),7),round(avg(rank),7))
print('charged incl replay',units*2)
