from fractions import Fraction as Q
count=0
for k in range(2,25):
    n=0
    remain=Q(1)
    total=0
    for j in range(k,1,-1):
        n+=2*((1<<j)-1)
        total+=remain*Q(2,1<<j)
        remain*=Q((1<<j)-1,4<<j)
        count+=1
    total+=remain
    assert total<=Q(5,1<<k) and n*total<20
    print(k,n,float(n*total))
print('iterations',count)
