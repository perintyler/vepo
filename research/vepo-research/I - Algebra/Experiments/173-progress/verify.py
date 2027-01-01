from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='33117c62c5b9a85d7d63802887bb2380e2217e5be51d52d139917943d34d5911'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ce3735680a4c5b9d11c8a869c6fb5473a8122d451dbabb64958ee87a6490f8dd'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PROGRESS.md','progress.py','test_progress.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
