"""Use projected response classes and the exact one-hit resident condition."""
from historybranchsize_native_control import project,closures,constraints,observed
from historycoldrepair_solver_control import answers


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    ps=[1,2,4,7,8]
    bs=[0,3,5,6,7]
    rows=answers(where,3,ps,bs)
    expected=[]
    for s in range(8):
        need=observed(tables,{s},{s})
        for p in ps:
            for b in bs:
                expected.append([len(xs)<=b and all(x%p!=s%p for x in xs) for xs in need])
    assert rows==expected
    print(len(rows)*3,"projected decisions, accepted",sum(map(sum,rows)))
