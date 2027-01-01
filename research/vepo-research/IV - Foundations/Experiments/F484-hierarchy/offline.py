from math import log
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def depths(h,batches):
    A=4**h
    cap=10*h+12
    boundary=1
    while 3**boundary+1<A:
        boundary+=1
    charge(((boundary+1)*(cap+1)+cap*(cap+1)//2)*batches)
    weights=[1+3**i for i in range(boundary+1)]
    val=[F(A)]*(boundary+1)
    results=[]
    for b in range(1,batches+1):
        new=[F(A)]*(boundary+1)
        widths=[0]*(boundary+1)
        val=val+[F(A)]*cap
        for k in range(1,cap+1):
            val=[val[1]/2]+[(val[i+1]+3*val[i-1])/4 for i in range(1,len(val)-1)]+[F(A)]
            val.pop()
            for i in range(boundary):
                alt=k*weights[i]+val[i]
                if alt<new[i]:
                    new[i]=alt
                    widths[i]=k
        val=new
        if b==1:
            assert val[0]/2<cap
        if results:
            assert val[0]/2<=results[-1][0]
        results.append((val[0]/2,widths[0]))
    print(h,boundary,[(round(float(c),4),k) for c,k in results])
    return results
for h in (0,2,8,16,32):
    result=depths(h,6)
    if not h:
        assert set(result)=={(F(1,2),0)}
    if h==2:
        assert result[1]==(F(39,8),2)
    if h==32:
        assert [i[1] for i in result[:2]]==[273,99]
        assert abs(float(result[1][0])-108.9601)<.00005
print('charged incl replay',used*2)
