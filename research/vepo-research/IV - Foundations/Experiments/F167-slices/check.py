from collections import Counter
units=0
def solve(k,w):
    global units
    n=2**k
    zero=[]
    one=[]
    for a in range(n):
        units+=n
        zero.append({x for x in range(n) if x&a==0})
        one.append({x for x in range(n) if x&a==a})
    raw=[]
    for a in range(n):
        for b in range(n):
            units+=1+len(zero[a])+len(one[b])
            assert units<=590000
            u=len(zero[a]|one[b])
            pred=(1<<(k-a.bit_count()))+(1<<(k-b.bit_count()))
            if not (a&b):pred-=1<<(k-(a|b).bit_count())
            assert u==pred
            raw.append((u+w*(a.bit_count()+b.bit_count()),a,b))
    print('relays',k,'premium',w,'best',min(raw),'fixed',min(row for row in raw if row[1]==row[2]))
    best=mincost(raw)
    print('minimizers',Counter((a.bit_count(),b.bit_count(),(a&b).bit_count()) for cost,a,b in raw if cost==best))
def mincost(raw):
    return min(row[0] for row in raw)
solve(4,2)
solve(6,7)
print('units',units)
