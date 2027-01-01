"""Measure full diversity and label count separately."""
from historycorpusnumber_first_control import number


def run(where,build=False):
    for n in range(100):
        ts=[(i,False) for i in range(n,-1,-1)]+[(0,True)]
        keys=list(range(n+1))
        assert len(set(keys))==n+1 and len(set(number(ts,keys)))==1+int(n>0)
    print("100 full and reduced widths")
