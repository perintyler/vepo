from math import prod,comb
used=0
for t in range(2,51,2):
    k=2*t+1
    for last in range(k+t+1,2*k+1):
        def p(w):
            return (last-w)*prod(w-k-j for j in range(1,t))
        assert used+last+1<150000
        used+=last+1
        assert p(k+t)>0 and all(p(i)<=0 for i in range(k+t))
        assert all(p(i)>=0 for i in range(k+1,last+1))
        assert -p(k-t)*(last-k-t)==comb(2*t-1,t-1)*(last-k+t)*p(k+t)
        if last<2*k:assert p(last+1)<0
        if t==2:print(last,-p(k-t),p(k+t))
print("units",used)
