from ancestry import run,Extension,syntax
from fractions import Fraction
from pathlib import Path
import json
folder=Path(__file__).parent
ids=("67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f",
     "39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a","412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d")
ops=json.loads((folder/'ops.json').read_text())
assert [(o["old_delta_id"],o["new_delta_id"]) for o in reversed(ops)]==list(zip(ids,ids[1:]))
calls=0
def inspect(delta,panel):
    global calls
    calls+=1
    assert calls<=2
    return syntax(delta,panel)
def bind(parent,index):
    assert parent==ids[index-1]
    return Extension(index,parent,ids[index])
for i in (1,2):
    panel=("research/foundations/triple_setup.py","research/foundations/test_triple_setup.py")
    trial=run(ids[0],panel,bind,depth=i,budget=i,survival=Fraction(1,2),inspect=inspect)
    assert trial.checks==((ids[i],()),)
    print(i,trial.checks)
print("calls",calls)
