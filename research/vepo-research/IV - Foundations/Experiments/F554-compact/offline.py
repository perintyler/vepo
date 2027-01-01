from itertools import product
def layout(n):
    assert n==5
    # Use first and last positions as initial probes for n=5.
    first=[[(h,s,i) for h in range(3)] for s,i in ((1,0),(0,4))]
    tail=[[(h,s,i) for h in range(3)] for s,i in ((0,0),(1,4))]
    core=[[(h,s,i) for i in range(1,4)] for h in range(3) for s in (0,1)]
    return first+tail+core
p=layout(5)
assert len(p)==10 and len(set(sum(p,[])))==30
def branch(marks):
    q={0,1}
    for h in range(3):
        a=(h,0,4) in marks
        b=(h,1,0) in marks
        if a and b:return {0,1}
        if a:q.update([3,5+2*h])
        elif b:q.update([2,4+2*h])
        else:q.update([4+2*h,5+2*h])
    return q
units=3*36**3+64*30
assert units<=750000
plans={frozenset(S):branch(S) for bits in product((0,1),repeat=6)
       for S in [{v for v,b in zip(p[0]+p[1],bits) if b}]}
def extremes(marks):
    for h in range(3):
        a=max([i for g,s,i in marks if g==h and s==0]+[-1])
        b=min([i for g,s,i in marks if g==h and s==1]+[5])
        if a>=b:return True
    return False
hist={}
for pairs in product(list(product(range(-1,5),range(6))),repeat=3):
    marks={(h,s,i) for h,xy in enumerate(pairs) for s,i in enumerate(xy) if 0<=i<5}
    seen=plans[frozenset(marks.intersection(p[0]+p[1]))]
    acquired={v for j in seen for v in p[j]}
    value=any(x>=y for x,y in pairs)
    assert extremes(marks&acquired)==value
    if not value:assert not extremes(marks|set(sum(p,[]))-acquired)
    hist[len(seen)]=hist.get(len(seen),0)+1
assert max(hist)==8
print(len(plans),sum(hist.values()),sorted(hist.items()))
print('units',units)
