from count213 import *
def reduce(n,O,E,w):
    f=cover(O,E,w)
    P=sum(b for b,v in O.items()if v[1])
    N=sum(O)^P
    D=(1<<n)-1
    while True:
        m=0
        for i in bits(D):
            a=sum(b for b in bits(P)if O[b][2]&i and not O[b][3]&D)
            c=sum(b for b in bits(N)if O[b][2]&D and not O[b][3]&i)
            if f(a|c)==sum(O[b][4]for b in bits(c)):m|=i
        if not m:break
        D^=m
    f.cache_clear()
    return D
if __name__=='__main__':
 for t,n,R in graphs():
    w=Work()
    O,E=vertices(R,w)
    D=reduce(n,O,E,w)
    M=sum(b for b,v in O.items()if v[2]&D)
    print(t,n,D.bit_count(),M.bit_count(),w)
    if t=='604':
        N=sum(b for b in bits(M) if not O[b][1])
        for b in bits(M):
            _,j,p,q,c,*_=O[b]
            if not j or E[b]&N:print(j,c,(p&D).bit_count(),(q&D).bit_count(),(E[b]&N)//(N&-N))
