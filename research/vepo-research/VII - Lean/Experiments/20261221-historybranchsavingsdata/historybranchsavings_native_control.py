"""Count direct omissions allowed by joint replies on a projected fixture."""
from historybranchsize_native_control import observed,project,closures
from historybranchsavings_bound_control import cases,extreme,saved


def run(where,build=False):
    order,gs=project()
    tables=[closures(3,order,gs,k) for k in (1,2)]
    hist=[0]*4
    for d,a in cases(3):
        joint,raw=observed(tables,d,a)
        assert joint<=raw
        diff=raw-joint
        assert diff==saved(3,d,a)
        assert (len(diff)==3)==extreme(3,d,a)
        hist[len(diff)]+=1
    print("projected savings histogram",hist)
