from probe700 import args
from repair_product import RepairProduct
from price_atlas import PriceAtlas
r=RepairProduct(*args())
p=PriceAtlas(r.items,r.local)
print('product',r.count,r.inputs,r.passive_count,r.work)
print('price',p.count,p.work)
for j in [0,1,1480311,1480312,p.count-1]:
    costs,k=p.select(j)
    assert p.rank(costs)==j and r.rank(r.select(k))==k
    assert {c for c,d in r.select(k)}==costs
    print(j,k,sorted(costs))
