"""Count indispensable rivals by direct projected collisions."""
from historybranchhierarchy_projection_control import constraints
from historybranchaugment_native_control import project,closures,complete
from historybranchsize_cones_control import size


def observed(tables,d,a):
    cube=set(range(8))
    return [{t for t in cube-a if not complete(table,d,cube-{t})} for table in tables]


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    for s in range(8):
        c=size(3,s.bit_count())
        assert list(map(len,observed(tables,{s},{s})))==[3,c,c]
    print("24 projected one-hit counts")
