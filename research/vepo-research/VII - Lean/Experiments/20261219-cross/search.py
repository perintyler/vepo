from itertools import product
from functools import cache
from collections import Counter

steps = 0


@cache
def U(t,k):
    if k==1:
        return 2**t
    if t==0:
        return 0
    return min(2**t//k,U(t-1,k)+U(t-1,k-1))


def strip(xs):
    return tuple(sorted(x for x in xs if x>1))


@cache
def valid(t,xs):
    global steps
    if not xs:
        return True
    if t==0 or sum(xs)>2**t or xs[-1]>t+1:
        return False
    for k in set(xs):
        if sum(x>=k for x in xs)>U(t,k):
            return False
    def options(k,n):
        for untouched in reversed(range(min(n,U(t-1,k))+1)):
            for peeled in reversed(range(n-untouched+1)):
                yield [k]*untouched+[1]*peeled, [k]*(n-untouched-peeled)+[k-1]*peeled
    for split in product(*(options(k,n) for k,n in Counter(xs).items())):
        steps += 1
        if steps>100000:
            raise RuntimeError("split budget")
        left,right = map(lambda parts:sum(parts,[]),zip(*split))
        if max(sum(left),sum(right))>2**(t-1):
            continue
        if valid(t-1,strip(right)) and valid(t-1,strip(left)):
            return True
    return False


for t in range(2,10):
    for k in reversed(range(3,t+2)):
        g=U(t,k)
        b=valid(t,(k,)*g)
        print(t,k,g,b,steps)
        if not b:
            break
    if not b:
        break
