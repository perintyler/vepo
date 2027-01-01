"""Check the minimum by deletion against projected reply collisions."""
from historybranchraw_native_control import project
from historybranchcorpus_raw_control import closures
from historybranchaugment_obligation_control import cases,demands


def complete(forced,d,a):
    observed={p for p in forced if d.intersection(p) and a.issuperset(p)}
    return all(observed & eq for p,eq in forced.items() if d.intersection(p))


def run(where,build=False):
    order,gs=project()
    for raw in [False,True]:
        forced=closures(3,order,gs,2 if raw else 1)
        count=0
        for d,a in cases(3):
            extra=demands(3,d,raw)-a
            assert complete(forced,d,a|extra)
            for x in extra:
                assert not complete(forced,d,set(range(8))-{x})
                count+=1
        print(count,"projected indispensable additions, raw",raw)
