from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def interval(h,d=2**16):
    def advantage(a):
        # Integer values scaled by d times number of fair continuation strings.
        charge(h*(h+1)//2)
        after=[0]*(h+1)
        for t in reversed(range(h)):
            after=[max(0,after[j]+after[j+1]+((d*(2*j-t)**2-a*h)<<(h-t)))
                   for j in range(t+1)]
        return after[0]
    low,high=0,d
    while high-low>1:
        mid=(high+low)//2
        if advantage(mid)>0:low=mid
        else:high=mid
    assert advantage(low)>0 and not advantage(high)
    return F(low,d),F(high,d)

def first_return(h):
    charge(h)
    time=reward=0
    q=F(1)
    for t in range(h):
        reward+=time
        if t and t%2==0:q*=F(t-1,t)
        time+=q
    return reward/(time*h)

for h in (2,3,4,8,16,32,64,96,128,192):
    low,high=interval(h)
    ret=first_return(h)
    assert ret<=high
    print(h,round(float(ret),7),float(low),float(high))
print('charged incl replay',used*2)
