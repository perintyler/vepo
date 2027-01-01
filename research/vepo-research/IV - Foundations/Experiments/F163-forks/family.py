units=0
for R in range(2,21):
    for m in range(2,21):
        base=(R-1)*m+R*m
        static=base+(R-1)*m*(m-1)
        for q in range(1,m):
            units+=1
            x=q*((R-1)*q+1)+(m-q)*(q+1+(R-1)*m)+(R-1)*m
            assert static-x==(R-2)*q*(m-q)
            assert 4*x>3*static
            for i in range(m if R==2 else 0):
                units+=m
                assert units<80000
                assert sum((i-j)%m<q for j in range(m))==q
        if R in (2,3,20) and m in (2,20):
            print(R,m,static,static-(R-2)*(m//2)*(m-m//2))
print('units',units)
