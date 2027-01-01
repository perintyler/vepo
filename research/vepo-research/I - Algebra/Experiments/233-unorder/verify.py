from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='edc6e0e23200a0dcbb8d2b283f8658fca5e20fa949af127b1e4887b16b951477'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='b2eedc87c77d2d682e16a88b58663c7af6946646be9b8d745a8c992fd4727e51'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('UNORDER.md','test_unorder.py','unorder.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
