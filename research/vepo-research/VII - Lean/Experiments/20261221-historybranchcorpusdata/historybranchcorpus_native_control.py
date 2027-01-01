"""Check the support law against projected reply classes."""
from historybranchraw_native_control import project
from historybranchcorpus_raw_control import check


def run(where,build=False):
    order,gs=project()
    for raw in [True,False]:
        count,r=check(3,order,gs,raw)
        assert (r==0)==raw
        print(count,"projected corpora, raw",raw,"strict",r)
