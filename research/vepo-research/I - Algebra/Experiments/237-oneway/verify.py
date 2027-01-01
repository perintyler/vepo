from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='e6638b6db2dc737fcdbdf5ffb1c4d95240329c2dbd612a5c9af001441863c4ce'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='395a78f0649027e4bb8c4086d6b93801b82fb5443cd569672e24c7cf122dba73'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ONEWAY.md','oneway.py','test_oneway.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
