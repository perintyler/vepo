from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='7cb0269fbb749b0bd632e6eeb0a3ded05e0f870d467c401760ea9bf99094614c'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f01bf6fe2da8eab038e5ad486819f656b84de29eda2120d7507f920aa341e0bd'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CHECKPOINTS.md','checkpoints.py','test_checkpoints.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
