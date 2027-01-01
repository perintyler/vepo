from fractions import Fraction
from pathlib import Path
import json
from ancestry import Extension,plan,run,syntax
import joint
base=Path(__file__).parent
ops=json.loads((base/'ops.json').read_text())
ids=[ops[-1]['old_delta_id']]+[o['new_delta_id'] for o in reversed(ops)]+['7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9']
assert all(o['old_delta_id']==ids[i] for i,o in enumerate(reversed(ops)))
op=json.loads((base/'last.json').read_text())[0]
assert op['old_delta_id']==ids[-2] and op['new_delta_id']==ids[-1]
opts=dict(depth=4,budget=4,survival=Fraction(2,3))
design=plan(**opts)
args=(design.parents,opts['survival'],1)
assert joint.verify(*args,joint.certify(*args))==design.failure==Fraction(65,81)
def bind(parent,index):
    assert parent==ids[index-1]
    return Extension(index,parent,ids[index])
trial=run(ids[0],['research/foundations/joint.py','research/foundations/test_joint.py'],bind,**opts)
assert trial.checks==((ids[-1],()),)
print(design,trial)
groups=json.loads((base/'syntax.json').read_text())['results']
assert all(g['delta_id']==ids[-1] and g['status']=='clean' for g in groups)
print('syntax paths',sum(len(g['files']) for g in groups))
