"""Compare modeled and projected graph partitions for canonical words."""
from historybranchraw_native_control import project
from historyviewprincipal_cones_control import execute,partition,menu,literal_eval,covers


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    for mode,expression in [(1,"rawPool"),(2,"reducedPool")]:
        words=literal_eval(''.join(execute(where,f"#eval {expression} 2")))
        observed={partition(small,w,mode,order) for w in words}
        assert observed==menu(where,2,expression,mode)
        coords={partition(small,[j,5],mode,order) for j in [2,3]}
        assert len(set(zip(*coords)))==4 and not all(covers(coords,k) for k in observed)
        print(mode,len(observed),"classes of questions, separating coordinates insufficient")
