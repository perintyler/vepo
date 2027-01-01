from compare import *
pool=B.copy()
for p,b in index: pool[p]|=b
assert valid(pool,boxes)
extras={}
for p in sorted(dom):
    c=max(costs[p][i.bit_length()-1] for i in bits(B[p]))
    for b in bits(dom[p]&~pool[p]):
        e=costs[p][b.bit_length()-1]-c
        if e<=20:
            pool[p]|=b
            if valid(pool,boxes):
                extras.setdefault(p,[]).append((max(0,e),b))
            else: pool[p]^=b
if __name__=='__main__':print(extras)
