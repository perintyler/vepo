"""Compare neighbor search to direct lists including a hit-only negative."""
from historybranchboundary_controls import execute
from historybranchboundary_check_control import border,expected
from historybranchaugment_output_control import inputs,generated,literal_eval


def rows(where):
    code=generated("(reports ts).map fun x => Option.getD x (2^n)")
    for (n,d,a),row in zip(inputs(),execute(where,code),strict=True):
        yield n,d,a,literal_eval(row)


def run(where,build=False):
    count=0
    for n,d,a,p in rows(where):
        for x,m in zip(p,expected(n,d,a),strict=True):
            assert x==next((y for y in border(n,a) if y in m),1<<n)
            count+=x!=1<<n and x not in border(n,d)
    assert count>0
    print(count,"witnesses beyond hit neighbors")
