from itertools import product
u=0
def bill(mask):
    global u
    base=1+8+8+2*sum(mask)
    worst=0
    for x in range(2):
        early={(i,y) for i,y in product(range(2),repeat=2) if mask[i*4+x*2+y]}
        missing=set(product(range(2),repeat=2))-early
        for bits in product(range(2),repeat=len(early)):
            seen=dict(zip(sorted(early),bits))
            pairs=set()
            triples=set()
            for y,a,b in product(range(2),repeat=3):
                u+=1
                assert u<500000
                if seen.get((0,y),a)==a and seen.get((1,y),b)==b:
                    pairs.add((a,b))
                    triples.add((y,a,b))
            worst=max(worst,base-2*len(early)+len(pairs)+len(triples))
    return worst
alls=[(bill(m),m) for m in product(range(2),repeat=8)]
fixed=[r for r in alls if len(set(r[1][:4]))==len(set(r[1][4:]))==1]
print(min(alls),fixed,'units',u)
assert min(alls)[0]==28 and min(fixed)[0]==29
