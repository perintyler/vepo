from reads import Source
from streaks import run,replay
from visibility import syntax
delta="dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627"
ss=tuple(Source(delta,"research/foundations/"+name+".py") for name in
         ("provenance","test_provenance","reads","test_reads","streaks","test_streaks","visibility","portfolio","capacity"))
trace=[]
def inspect(d,names):
    assert len(trace)<8
    trace.append((d,names))
    return syntax(d,names)
r=run(ss,3,2,1,inspect=inspect)
assert r.split is not None and r.split.cuts==(3,6)
assert r.streaks==(0,)*9
rr=replay(ss,3,r.split,inspect=inspect)
assert rr==r and len(trace)==8
print(r)
print(trace)
