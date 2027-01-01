import json
from pathlib import Path
from inspection import optimize,run,syntax
from fractions import Fraction as Q
ids=('7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9','afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed')
paths=tuple("research/foundations/"+s for s in ["joint.py","test_joint.py","wave_game.py"])
calls=[]
def observe(delta,names):
    assert len(calls)<3
    calls.append((delta,names))
    return syntax(delta,names)
plan=optimize(2,3,2,Q(1,2))
trial=run(ids,paths,plan.widths,Q(1,2),inspect=observe)
assert trial.design==plan and trial.reads==4 and trial.decision=='retain'
assert calls==[(delta,paths[:2]) for delta in ids]
print(trial)
groups=json.loads((Path(__file__).parent/'syntax.json').read_text())['results']
assert all(g['delta_id']==ids[-1] and g['status']=='clean' for g in groups)
print('syntax paths',sum(len(g['files']) for g in groups))
