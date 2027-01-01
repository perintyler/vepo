from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='f78c0f0c6420ac28aff5b6f1793c5dea6477a162f95e681b7dc26af3bfbec299'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f4b8eee166287e9e9cd2774c92407194a5188f45caf833021b7eb8de0994700b'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LOCALPLAN.md','localplan.py','test_localplan.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
