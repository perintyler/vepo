from fractions import Fraction
import json
from pathlib import Path
from provenance import Trial,run,syntax
ids=('7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9','afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed','43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482')
panel=tuple(Trial(d,'research/foundations/'+path,tuple(scope)) for d,path,scope in zip(ids,
    ('joint.py','inspection.py','provenance.py'),('ab','bc','ca')))
calls=[]
def check(delta,names):
    assert len(calls)<4
    calls.append((delta,names))
    return syntax(delta,names)
for pair in [(0,2),(1,1)]:
    ranks=iter(pair)
    record=run(panel,2,Fraction(1,2),inspect=check,draw=lambda _:next(ranks))
    assert not record.witness and record.selection==pair
    assert record.observations==tuple((panel[i],False) for i in dict.fromkeys(pair))
    print(record)
assert len(calls)==3
groups=json.loads((Path(__file__).parent/'syntax.json').read_text())['results']
assert all(g['delta_id']==ids[-1] and g['status']=='clean' for g in groups)
print('syntax paths',sum(len(g['files']) for g in groups))
