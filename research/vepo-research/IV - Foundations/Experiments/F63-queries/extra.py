from pathlib import Path
exec(Path(__file__).with_name("verify.py").read_text().split("for n,A in tasks:")[0])
B=[(n,masks(n)) for n in range(5,8)]
cost=sum(n*len(A)+ceil(n/2)*len(A)**2 for n,A in B)
assert cost<40000
print("extra",cost)
for n,A in B:
    rows = [tuple(Q(i==j) for j in range(n)) for i in range(n)]
    for q in A:
        out=shrink(rows,[q])
        for z in A:
            rem=shrink(out,[z])
            assert len(rem)==ceil(n/4)>=2 and len({dot(q,row) for row in rem})==1
    print(n,len(A)**2,len(rem))
