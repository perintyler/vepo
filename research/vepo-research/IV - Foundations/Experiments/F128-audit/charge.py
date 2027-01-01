def bill(n,e,k):
    return (256+32*n)*n*k+5*n*n*(e+10)+n**3+(2**e)*(2*n+e+1)
batch=5000+bill(3,5,2)+sum(bill(4,4,k) for k in range(1,5))+bill(5,6,5)
for n,e in [(1,1),(1,3),(3,4),(4,6),(5,7)]:
    batch+=sum(bill(n,e,k) for k in range(1,n+1))
batch+=bill(5,7,5)+bill(1,4,1)
total=20000+4*batch
assert total<=3000000
print(batch,total)
