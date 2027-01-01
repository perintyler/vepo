from math import comb
from fractions import Fraction as F

used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def stop(k,j):
    # Beta(j+1,k-j+1) mass on wrong side of one half
    charge(1+min(j,k-j))
    return F(sum(comb(k+1,i) for i in range(1+min(j,k-j))),2**(k+1))

def iid(k):
    charge(k+1)
    return F(sum(comb(k,j)*3**min(j,k-j) for j in range(k+1)),2*4**k)

def one(k):
    j=(k+1)//2
    return F(comb(2*j,j),2*4**j)

def solve(L):
    cap=L//2
    charge(cap+1)
    fixed=min((L*one(k)+k,k) for k in range(cap+1))
    naive=min((L*iid(k)+k,k) for k in range(cap+1))
    def start(k):
        risks=[stop(k,j) for j in range(k+1)]
        assert sum(risks)==(k+1)*one(k)
        best=[(x*L,0) for x in risks]
        charge((k+1)*cap)
        for m in range(cap):
            t=k+m
            if t%2==0:
                a=t//2
                gain=F(comb(2*a+2,a+1),2*4**(a+1))
                for j in range(k+1):
                    tie=F((k+1)*comb(a,j)*comb(a,k-j),(t+1)*comb(t,k))
                    risks[j]-=gain*tie
                assert sum(risks)==(k+1)*one(t+1)
            best=[min(v,(m+1+r*L,m+1)) for v,r in zip(best,risks)]
        return k+sum(cost for cost,_ in best)/(k+1),k,[m for _,m in best]
    value,k,widths=min(start(k) for k in range(int(fixed[0])+1))
    assert naive[0]<=fixed[0] and value<=fixed[0]
    print(L,naive[1],round(float(naive[0]),5),fixed[1],round(float(fixed[0]),5),
          k,round(float(value),5),widths)
for L in (2,16,32,64,128,256,512):
    solve(L)
print('charged incl replay',used*2)
