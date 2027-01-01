"""Verify both tight limits by independently dropping a dimension."""
from historycapacityfinite_rows_control import trial,cases,models,product


def run(where,build=False):
    gs=list(cases())
    jobs=[(a,gs[1],m,(1,2),(1,2)) for a in gs[3:] for m in range(3)]
    for (a,_,m,lo,hi),answer in zip(jobs,trial(where,jobs),strict=True):
        n,s,*w=answer
        if n>0:
            assert not list(models(*a,(n-1,s,w)))
        if s>m:
            assert not list(models(*a,(n,s-1,w)))
    print(len(jobs),"tight capacity checks")
