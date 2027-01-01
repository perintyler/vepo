from equal import *
d,f,A,B=open_slices(Path(sys.argv[1]))
indices=[i for i in labels(S) if A[i-1]!=B[i-1]]
conditions=[B[i-1] for i in indices]+[A[i-1] for i in labels(S) if A[i-1]!=1]
t=reduce(or_,map(f.support,conditions))
# support of conjunction may be smaller than union
print(labels(t))
fixed=mask&~bit(133)
# enumerate only the variables of the reduced conjunction and shared variable digits
z=1
for i in indices:z=d.op(z,B[i-1],False)
t=f.support(z)|reduce(or_,(f.support(A[i-1]) for i in labels(S)))
assert t.bit_count()<=15 and not fixed&t
hist=Counter()
i=t
while True:
    if d.value(i,[z]):
        w=(d.value(i,A)&S).bit_count()
        hist[w]+=1<<(w-fixed.bit_count()-t.bit_count())
    if not i:break
    i=(i-1)&t
print(t.bit_count(),hist,sum(hist.values()))
assert sum(hist.values())==28560872488395614252433408
