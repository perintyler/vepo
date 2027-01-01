"""Check returned masks and absence against complete enumeration."""
from historybranchdiagnosis_controls import execute
from historybranchaugment_output_control import inputs,generated,literal_eval
from historybranchhierarchy_repairs_control import expected
from historybranchdiagnosis_list_control import candidates


def answers(where):
    rows=execute(where,generated("(report ts).map fun x => Option.getD x (2^n)"))
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        yield n,d,a,literal_eval(row)


def run(where,build=False):
    count=0
    for n,d,a,p in answers(where):
        cs=candidates(n,d,a)
        for t,xs in zip(p,expected(n,d,a),strict=True):
            assert (t==1<<n)==(not xs)
            assert t==next((x for x in cs if x in xs),1<<n)
            count+=1
    print(count,"diagnostics on duplicated and failed events")
