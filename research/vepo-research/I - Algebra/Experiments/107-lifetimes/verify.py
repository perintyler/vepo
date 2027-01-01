from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="475682161cb018ea8650b6c7ab0d17a457f5cf8b98879d84d5665f36af492267"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='85c4edb9ded8f8f0ed8ef0af35a41564daf22240bf71764b2d6eb96837722ee6'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LIFETIMES.md','lifetimes.py','test_lifetimes.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
