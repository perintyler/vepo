def formula(n,d,f):
    m=(1<<n)-1
    a,b=f&m,f>>n
    def scores():
        for l in range(n+1):
            for u in range(l,n+1):
                z=(1<<u)-(1<<l)
                if (a&z).bit_count()>d or (b&z).bit_count()>d:continue
                if z and (a>>(u-1)&1 or b>>l&1):continue
                yield u-l+(a&((1<<l)-1)).bit_count()+(b>>u).bit_count()
    return n+max(scores())


def main():
    sets=[s for s in range(128) if s.bit_count()<=2]
    assert len(sets)**2*3*36==90828
    hist=[sum(formula(7,d,a|(b<<7))<=9 for a in sets for b in sets) for d in range(3)]
    print(hist)
    assert hist[0]>0 and hist[1:]==[0,0]
main()
