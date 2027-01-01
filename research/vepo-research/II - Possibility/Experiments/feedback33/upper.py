from occupancy import *
def loose(a):
    b=8-a
    score=F()
    for j,n in enumerate(seen(4,a)):
        k=4-j
        v=min(cover(k,k,b),2*cover(4,k,b))
        if k==1: v=min(v,1-F(1,2)**b)
        score+=F(n,4**a)*v
    return score

def bound(n):
    counts=[(i,j,k,n-i-j-k) for i in range(n+1) for j in range(n-i+1) for k in range(n-i-j+1)]
    left=[v for v in counts if tuple(sorted(v))==v]
    attempts=len(left)*len(counts)
    print('latent',n,attempts)
    for a in range(9):
        b=8-a
        v=loose(a)
        if v>F(602,729):
            def pay(q):
                prob=[comb(n-sum(r for i,r in enumerate(q) if x>>i&1),b) for x in range(16)]
                for i in range(4):
                    for x in range(16):
                        if x>>i&1: prob[x]=prob[x^(1<<i)]-prob[x]
                return [prob[x]*seen(4,a)[4-x.bit_count()]//comb(4,x.bit_count()) for x in range(16)]
            table={q:pay(q) for q in counts}
            z=max(sum(max(a,b) for a,b in zip(table[p],q)) for p in left for q in table.values())
            v=min(v,F(z,4**a*comb(n,b)))
        print(a,v,round(float(v),5))
if __name__=='__main__': bound(11)
