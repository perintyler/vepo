"""Intersect the successful reduced completions, including redundant acquisitions."""
from historybranchaugment_least_control import minimum,cases,demands
from historybranchsupport_support_control import failures


def reduced(n,d,a):
    out=set()
    for s in d:
        for j in range(n):
            key=s|1<<j
            if not any((key|x)!=key and key&~(x|1<<j)==0 for x in d):
                out.add(s^1<<j)
    return out-a


def run(where,build=False):
    count=0
    for d,a in cases(3):
        r=minimum(3,d,a,lambda n,x,y:not failures(n,x,y))
        assert r==reduced(3,d,a)
        assert r<=demands(3,d,False)-a<=demands(3,d,True)-a
        count+=1
    print(count,"reduced minima and inclusions")
