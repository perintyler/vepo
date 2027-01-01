"""Verify which acquisitions survive deletion from a complete cube."""
from historybranchsupport_support_control import cases
from historybranchcorpus_raw_control import support,required


def demands(n,d,raw):
    union=0
    for s in d:
        union|=s
    return {t for s in d for t in range(1<<n) if required(s,t)
            and (raw or (s and t) or not union & ~(s^t))}


def run(where,build=False):
    count=0
    for n in range(4):
        full=set(range(1<<n))
        for d,a in cases(n):
            if a!=d:
                continue
            for raw in (True,False):
                assert demands(n,d,raw)-d=={x for x in full-d if not support(n,d,full-{x},raw)}
                count+=1
    print(count,"deletion tests over hit sets")
