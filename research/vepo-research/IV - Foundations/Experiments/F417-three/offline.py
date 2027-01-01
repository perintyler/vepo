from itertools import combinations_with_replacement,combinations
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def pred(q,d):
    t=max(0,min(q//d,q//(d-1)-1))
    return max(2*q,2*q-d+1+(q-d+1)*t)
def check(q,d):
    best=2*q
    for k in range(1,q+1):
        for z in combinations_with_replacement(range(1,q+1),k):
            charge(1)
            a=z[::-1]
            needed=sum(x+1 for x in a[:d-1])
            if needed>q or (k>=d and sum(a[:d])>q):continue
            extra=q-needed
            n=q+sum(a)+extra
            best=max(n,best)
    assert best==pred(q,d)
    return best
for q in range(1,9):
    print(q,[check(q,d) for d in range(3,7)])
def actual(q,d):
    n=pred(q,d)
    t=max(0,min(q//d,q//(d-1)-1)) if n>2*q else 0
    groups=[set(range(i*(t+1),(i+1)*(t+1))) for i in range(q)]
    free=set(range(q*(t+1),n))
    classes=set()
    for k in range(d+1):
        for w in combinations(range(n),k):
            charge(2*q+2)
            p=tuple(i for i,g in enumerate(groups) if g.intersection(w))
            if len(p)==d:
                ask=set().union(*(groups[i]-{min(groups[i])} for i in p))
            else:
                ask=free.union(*(groups[i] for i in p if len(groups[i])>=2))
            assert len(ask)<=q
            code=p,tuple(sorted(ask.intersection(w)))
            assert code not in classes
            classes.add(code)
    print(q,d,n,len(classes))
for q,d in ((4,3),(6,3),(7,3),(6,4)):actual(q,d)
# A path of three edges loses the middle edge.
assert {0,1}|{2,3}=={0,1}|{1,2}|{2,3}
print('with replay',2*units)
