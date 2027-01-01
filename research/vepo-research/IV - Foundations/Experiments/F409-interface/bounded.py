from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=375000
    units+=k
def check(N,S):
    d=max(2,(N+S-1)//S)
    b=N//S
    k=1
    while (b*d)**k<N:k+=1
    # Store only the k positive digits of each word.
    charge(6*N*k+2*d*k)
    loads=[[0,0] for _ in range(d*k)]
    words=set()
    for i in range(N):
        digit=i%d
        m=i//d
        active=[]
        for j in range(k):
            shift=0
            if j:
                shift=m%d
                m//=d
            label=m%b+1
            m//=b
            slot=j*d+(digit+shift)%d
            active.append((slot,label))
            loads[slot][0]+=1
            loads[slot][1]+=label
        assert not m
        words.add(tuple(active))
    assert len(words)==N
    assert max(l for l,_ in loads)<=S and max(c for _,c in loads)<=N
    m=min(N,S)
    serial=(N+S-1)//S-1
    while m>1:
        z=min(m,N//m+1)
        assert m*(z-1)<=N
        m=(m+z-1)//z
        serial+=1
    return d*k,serial,k*N
for N in range(2,23):
    for S in range(1,N+1):check(N,S)
for N in (257,1024):
    for S in (1,4,16,64,128,256,N):print(N,S,*check(N,S))
print('with replay',2*units)
