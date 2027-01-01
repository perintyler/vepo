from math import comb, sqrt
units=0
def charge(c):
    global units
    assert units+c<=750000
    units+=c
def design(N,x):
    K=N.bit_length()-1
    a={n:1/n+K/N for n in [2**i for i in range(1,K+1)]}
    Z=sum(a.values())
    prev=pc=m1=m2=total=0
    cap=0
    for n,w in a.items():
        k=K-n.bit_length()+1
        charge(1+n+k)
        p=(1+x)/2
        b=[comb(n,i)*p**i*(1-p)**(n-i) for i in range(n+1)]
        v={0:1.}
        c=0
        for j in range(1,k+1):
            charge(len(v)*(n+1))
            c+=sum(v.values())*n
            u={}
            for s,t in v.items():
                for i,z in enumerate(b):
                    r=s+2*i-n
                    if r*r>=9*j*j*n:
                        u[r]=u.get(r,0)+z*t
            v=u
        g=sum(v.values())
        if k and n*x*x<=.25:
            assert g<=2*2**(-4*k)+1e-13 and c<=2*n
        if n*x*x>=36:
            assert 1-g<=2*2.71828**(-n*x*x/8)+1e-12
        d=g*(1-prev)+prev*(1-g)
        sq=sum(t*((2*i-n)**2-n)**2/(n*(n-1))**2 for i,t in enumerate(b))
        m1+=(g-prev)*sum(t*((2*i-n)**2-n)/(n*(n-1)) for i,t in enumerate(b))
        total+=(pc+c+n*d)*w/Z
        m2+=sq*d*Z/w
        cap=max(cap,n*(1+k)+(n//2*(1+k) if n>2 else 0))
        prev,pc=g,c
    assert abs(m1-x*x)<1e-11 and cap<=1.5*N
    assert m2<=2000*(x*x+1/(N*K)) and total<=10*K*(1+N*x*x)
    return total,m2
for K in range(2,10):
    N=2**K
    vals=[design(N,i/16) for i in range(17)]
    f,s=vals[0]
    p=1/N
    pop=[((1-w)*f+w*c)*((1-w)*s+w*r-p*p) for i,(c,r) in enumerate(vals) if i*i>=256*p for w in (256*p/(i*i),)]
    print(N,*(round(q,6) for q in (f,s*N*K,max(pop)*N/K,min((1-p)*(n*p+2/(n-1)) for n in range(2,N+1))*N/K)))
print('units',units)
