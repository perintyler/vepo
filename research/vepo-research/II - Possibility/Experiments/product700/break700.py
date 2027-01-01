from probe700 import args
from product_proof import verify
from price_atlas import PriceAtlas
from repair_product import RepairProduct
def rejected(role,func):
    try:func()
    except ValueError:print('rejected',role)
    else:raise AssertionError(role)
p,d,f=args()
C={i:(j,k,v,set(g)) for i,j,k,v,g in f["choices"]}
T=dict(f["passive"])
i=next(i for i,(j,k,v,g) in C.items() if j!=k)
j,k,v,g=C[i]
rejected("wrong supplier",lambda:verify(p,d,C|{i:(j,k,i,g)},T))
rejected("missing alternative",lambda:verify(p,d,C|{i:(j,k,v,{j})},T))
rejected("passive observer",lambda:verify(p,d,C,T|{min(T):j}))
r=RepairProduct(p,d,f)
prices=PriceAtlas(r.items,r.local)
for code,aliases in enumerate(r.patterns.values()):
    for a in range(len(aliases)):
        assert r.rank(r.select(code,a))==code
rejected("bad alias",lambda:r.select(0,64))
rejected("bad passive",lambda:r.source(0,0,r.passive_count))
rejected("missing tie",lambda:r.rank(list(r.select(r.count-1))[:-1]))
rejected("invented price",lambda:prices.rank({(0,0,0)}))
print('aliases',sum(map(len,r.patterns.values())))
