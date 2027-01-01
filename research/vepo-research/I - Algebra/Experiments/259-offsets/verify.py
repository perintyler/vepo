from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='4f8fb6430d4d128af7c3297be1d54d41c75dc7d9e19f4f742d9e9b80d0f08d69'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fecd82b0e2e92a753ece32d2ee15a4c4ee5f8e6cc5f537eb0714d693404f621e'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('OFFSETS.md','offsets.py','test_offsets.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
