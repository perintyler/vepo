from wave_game import Game,Extension,bound,certify,run,syntax
from fractions import Fraction as F
from pathlib import Path
import json
folder=Path(__file__).parent
ids=("67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f",
     "39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a","412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d","ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034")
ops=json.loads((folder/'ops.json').read_text())
assert [(o["old_delta_id"],o["new_delta_id"]) for o in reversed(ops)]==list(zip(ids,ids[1:]))
calls=0
def check(delta,paths):
    global calls
    calls+=1
    assert calls<=3
    return syntax(delta,paths)
def bind(parent,index):
    assert parent==ids[index-1]
    return Extension(index,parent,ids[index])
g=Game(((),(0,)),F(2,3),3,6)
result=run(g,certify(g),3,ids[0],["research/foundations/triple_setup.py",
    "research/foundations/test_triple_setup.py"],bind,inspect=check)
assert result.progress==3 and result.work==6 and result.final==ids[-1]
for w in result.waves: print(w.action,w.progress,w.chosen,w.faults)
print(calls)
g=Game(((),(0,0),(0,),(0,1)),F(2,3),4,14)
p=bound(g,certify(g),31,repeat=10)
u=(1-p)/(1+p)
exponent_lower=sum(u**i/i for i in range(1,10,2))/20
assert exponent_lower>F(124,10000)
print('example',p,'exponent exceeds',float(exponent_lower))
r=json.loads((folder/'syntax.json').read_text())['results']
assert all(o['status']=='clean' and o['delta_id']==ids[-1] for o in r)
print('paths',sum(len(o['files']) for o in r))
