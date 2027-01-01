from fold583 import *
r=Random(583)
w=Work()
total=0
for t in range(200):
    P={j:r.randrange(1<<r.randint(0,6)) for j in range(8)}
    a=Image(P,w)
    A=defaultdict(list)
    for s in range(256):
        S=set(bits(s))
        A[join(P[j] for j in S)].append(S)
    assert len(A)==a.size and Counter(map(len,A.values()))==a.part
    for k in range(a.size):
        S=a.select(k)
        U=join(P[j] for j in S)
        assert S==set.union(*A[U])
        assert all(a.rank(T)==(k,len(A[U])) for T in A[U])
        total+=len(A[U])
print('tiny',total,dict(w))
for name,P,M in domains():
    a=Image(P,w)
    b=Image(M,w)
    assert b.size%a.size==0
    print(name,'ratio',b.size//a.size,'classes',len(a.tables),'terms',sum(len(T) for h,T,A in a.tables),'free extras',len(a.free-b.free))
