from single import Single
for n in (5,10,14,30,55):
    h=[(i,n+i,n+i+1) for i in range(n)]
    for factor in (True,False):
        if n>14 and not factor:continue
        g=Single([0]*(2*n+2),h,3,factor=factor)
        assert len(g.locations(range(n)))==n+2
        assert g.work['states']==(n*(n+1)//2 if factor else (1<<n)-1)
        print(n,factor,g.work,flush=True)
h=[(0,1),(2,3),(2,4)]
for ranks in ([0,1,1,1,1,0],[0]*6):
    g=Single(ranks,h,2)
    print('product',ranks,g.locations([0]),g.locations([3,4]),g.locations([0,3,4]))
