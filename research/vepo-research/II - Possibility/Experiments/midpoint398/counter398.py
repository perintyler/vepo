F=[0,16,28,30,1,15,29]
assert all((a^b).bit_count()<=2 for a,b in zip(F[:3],F[1:4]))
assert sum((a^b).bit_count()for a,b in zip(F[:3],F[1:4]))==(F[0]^F[3]).bit_count()
B=[1^15,1^29]
for b in B:assert [x for x in F if not (x^1)&~b]==[1,1^b]and b.bit_count()>2
assert all(any((x^a)&b==b for a in [0,30]for b in B)for x in F)
print("counter",B)
