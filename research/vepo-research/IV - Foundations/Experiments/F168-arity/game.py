from itertools import product
units=0
def one(k):
    global units
    # F=y on the k queried inputs. Missing entries allow any value.
    res=[]
    for p,q in product(range(16),repeat=2):
        rows=set()
        for y,z,f in product(range(2),repeat=3):
            units+=1
            if y<k and f!=y:continue
            i=2*y+z
            rows.add(((p>>i)&1,(q>>i)&1,z,f))
        def count(i,j):return len({(r[i],r[j]) for r in rows})
        res.append((3*count(0,1)+sum(count(i,2)+2*count(i,3) for i in (0,1)),p,q))
    return max(res)
values=[one(k)[0] for k in range(3)]
print('terminal maxima',values)
for a,b in product(range(3),repeat=2):
    print('mask counts',a,b,'relay premium plus jobs',max(b+values[a],a+values[b]))
print('units',units)
