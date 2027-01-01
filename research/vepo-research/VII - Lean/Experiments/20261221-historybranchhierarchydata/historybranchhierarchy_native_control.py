"""Test all support verdicts against direct collision constraints on projected ranks."""
from historybranchhierarchy_projection_control import constraints
from historybranchhierarchy_repairs_control import expected
from historybranchaugment_native_control import project,closures,complete,cases


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    counts=[0]*3
    for d,a in cases(3):
        for i,missing in enumerate(expected(3,d,a)):
            assert complete(tables[i],d,a)==(not missing)
            counts[i]+=not missing
    assert counts[0]>counts[1]>counts[2]
    print("complete counts in 6561 projected corpora",counts)
