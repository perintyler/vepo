from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='f29c109a78ce52cd424b2a59f85f05cc7aa5acc828d22bc2ad80eea5ed6381c0'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fad9a39f510bb787e89505aa99d82b7798952cf466fc8105bd5a057417d45cc4'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('RESIDUALS.md','residuals.py','test_residuals.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
