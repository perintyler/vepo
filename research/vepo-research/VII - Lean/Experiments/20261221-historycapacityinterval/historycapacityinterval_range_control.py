"""Compare all small interval tests to the forced-set formula."""
from historycapacity_systems_control import cases,accepted,profile,product
from historycapacitypositive_law_control import maximum
from functools import cache


def pays(w,v,lo,hi):
    return sum(hi[k] for k in w-v)<=sum(lo[k] for k in v-w)


def criterion(a,c,m,lo,hi):
    return a is None or any(x>y for x,y in zip(lo,hi,strict=True)) or (
        c is not None and maximum(a)>=maximum(c)
        and all(sum(hi[k] for k in w)<=m or any(pays(w,v,lo,hi) for v in a) for w in c))


def box(lo,hi):
    return product(*(range(x,y+1) for x,y in zip(lo,hi,strict=True)))


@cache
def decisions(cap):
    return accepted(cap)


def verify(m,lo,hi):
    ps=list(map(profile,cases()))
    ok=set(product(range(len(ps)),repeat=2))
    for slots,size,w in product(range(3),range(m,max(m,sum(hi))+1),box(lo,hi)):
        seen=decisions((slots,size,w))
        ok={(i,j) for i,j in ok if not seen[i] or seen[j]}
    assert ok=={(i,j) for i,j in product(range(len(ps)),repeat=2)
               if criterion(ps[i],ps[j],m,lo,hi)}


def run(where,build=False):
    count=0
    ws=list(product(range(3),repeat=2))
    for m,lo,hi in product(range(4),ws,ws):
        verify(m,lo,hi)
        count+=1
    print(count,"interval and floor combinations, including empty intervals")
