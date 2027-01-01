from math import comb
from functools import cache
charged=0
def charge():
    global charged
    assert charged<85000
    charged+=1
@cache
def best(n,r,b):
    charge()
    if r==0:return n,[]
    if b==1 or n<=r:return 0,[]
    win=0
    sizes=[]
    for t in range(1,n):
        count=0
        for j in range(max(0,t+r+1-n),min(r,t)+1):
            charge()
            count+=comb(t,j)*best(n-t,r-j,b-1)[0]
        if count==win:sizes.append(t)
        if count>win:win=count;sizes=[t]
    return win,sizes
@cache
def tail(n,r,b,k,index):
    charge()
    if r==0:return comb(n,k)
    if b==1 or n<=r:return 0
    t=best(n,r,b)[1][index]
    ans=0
    for j in range(max(0,t+k-n),min(r,t)+1):
        charge()
        ans+=comb(t,j)*tail(n-t,r-j,b-1,k-j,index)
    return ans

bad=[[],[]]
mono=[[],[]]
for n in range(2,17):
    for r in range(1,n):
        for b in range(2,6):
            value,sizes=best(n,r,b)
            for idx in (0,-1):
                prev=value
                for k in range(r+1,n+1):
                    count=tail(n,r,b,k,idx)
                    if k==r+1:assert count==value
                    if count*comb(n,r+1)>value*comb(n,k):
                        bad[idx].append((n,r,b,k,sizes,count))
                    if k>r+1 and count*comb(n,k-1)>prev*comb(n,k):
                        mono[idx].append((n,r,b,k))
                    prev=count
print("peak",[(len(t),t[:3]) for t in bad])
print("mono",[(len(t),t[:3]) for t in mono],charged)

