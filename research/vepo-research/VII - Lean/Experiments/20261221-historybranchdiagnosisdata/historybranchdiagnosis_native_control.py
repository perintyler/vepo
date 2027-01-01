"""Check returned witnesses via direct collision classes on projected ranks."""
from historybranchdiagnosis_output_control import answers
from historybranchsize_native_control import observed,project,closures,constraints


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    count=0
    for n,d,a,p in answers(where):
        if n!=3:
            continue
        for t,xs in zip(p,observed(tables,d,a),strict=True):
            assert (t in xs) if xs else t==8
            count+=t!=8
    print(count,"projected indispensable diagnoses")
