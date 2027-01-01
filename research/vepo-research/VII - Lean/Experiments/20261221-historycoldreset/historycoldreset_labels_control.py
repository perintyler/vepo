"""Retain labels on old encoded views. Reset unseen ones to an old initial label."""
from itertools import product
from historycoldpast_preview_control import view


def cuts(t,d):
    return [view(t,i,d) for i in range(len(t)+1)]


def assignment(t,d,labels):
    seen=dict(zip(cuts(t,d),labels,strict=True))
    return seen,lambda v:seen.get(v,labels[0])


def valid(t,d,g,u):
    seq=[u[g(v)] for v in cuts(t,d)]
    return seq[0] is None and all((not hit or x is not None and x==seq[i])
        and seq[i+1] in (None,seq[i],x) for i,(x,hit) in enumerate(t))


def run(where,build=False):
    count=0
    for t in product([(0,False),(1,False),(0,True)],repeat=2):
        for d in range(3):
            for labels in product(range(2),repeat=3):
                seen,g=assignment(t,d,labels)
                assert [g(v) for v in cuts(t,d)]==list(labels)
                for v in cuts(((None,False),(1,False)),d):
                    assert g(v) in labels
                count+=1
    print(count,"label assignments")
