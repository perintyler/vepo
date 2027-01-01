from q588 import *
r=Random(588)
for _ in range(300):
    A={m:r.randint(-9,9) for m in range(1,32)}
    T={s:(sum(v for k,v in A.items() if k&s),0) for s in range(32)}
    assert coverage(T)=={m:d for m,d in A.items() if d}
assert coverage({0:(0,0),1:(1,0),2:(1,0),3:(3,0)})[3]==-1
print('inversion',300)
p,C,J,ix,S,trans,P,M,B,A=domain()
w=Work()
Y=Image({j:sum(1<<i for i,g in enumerate(A) if j in g) for j in B},w)
X=Image(B,w)
print('coverage',Y.size,len(Y.tables),sum(len(t) for h,t,c in Y.tables),max(len(t) for h,t,c in Y.tables),dict(w))
assert X.part==Y.part and X.size==Y.size
print('labels',sum(map(len,A)),max(map(len,A)))
