"""Construct and falsify the missing implication for every failed obligation."""
from historybranchsupport_support_control import failures,cases,sparse,faithful,local


def run(where,build=False):
    count=0
    for d,a in cases(3):
        for s,i in failures(3,d,a):
            gs=sparse(3,s,i)
            assert faithful(d,a,gs) and not local(3,s,gs)
            count+=1
    print(count,"faithful panels failing full recognition")
