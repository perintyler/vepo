from itertools import product
states=list(product(range(2),repeat=3))
old=[v for v in states if v[0] and v[1]==v[2]]
new=[v for v in states if not v[0] and v[1]!=v[2]]
changes=[{i for i in range(3) if a[i]!=b[i]} for a,b in product(old,new)]
assert set.intersection(*changes)=={0} and min(map(len,changes))==2
print('pairs',len(changes),'lower',1,'price',2)
