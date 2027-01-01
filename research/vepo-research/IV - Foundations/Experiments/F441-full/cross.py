from itertools import permutations,product
m=4
seen=[{} for _ in range(12)]
leaf=0
for p,q in product(permutations(range(m)),repeat=2):
    x,y=p.index(0),q.index(0)
    hit=(x==0 or y==1)+2*(x==1 or y==0)
    if x==y and x<2:
        assert x!=2 and y!=3
        leaf+=1
        continue
    assert hit!=3
    for b in range(m):
        g=(p[b],4+b,8+q[b])
        for z in g: seen[z][g]=seen[z].get(g,0)|hit
print(leaf,[sum(v==3 for v in c.values()) for c in seen])
assert all(3 in c.values() for c in seen)
print('charged incl replay',2*24**2*13)
