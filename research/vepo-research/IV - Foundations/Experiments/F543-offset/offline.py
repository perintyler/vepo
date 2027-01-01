def reads(n,r,b,s,x,y):
    for i in range(r-1):
        u=s+b*i
        v=b+1-s+b*i
        if x<u and y<v:return u+v
        if x<u:return n+u-x
        if y<v:return n+v-y
    return 2*n-u-v
cases=[(r,c) for r,c in [(2,1),(2,4),(3,2),(3,5),(4,3),(5,2),(7,1),(8,2)]]
units=sum(r*(2*c)*((4*r-5)*c+2)**2 for r,c in cases)
assert units<=750000
for r,c in cases:
    n=(4*r-5)*c+1
    b=2*c
    def charge(x,y):
        return sum(reads(n,r,b,s,x,y)-n for s in range(1,b+1))
    worst=max(charge(x,y) for x in range(n+1) for y in range(n+1))
    assert worst==b*(c+0.5)==charge(0,n)
    cut=sum(charge(n-i,i) for i in range(n+1))/(b*(n+1))
    lower=(n+1)/(4*r-3)-1
    assert lower<=cut<=worst/b
    print(r,c,n,worst/b,round(cut,4),round(lower,4))
print('units',units)
