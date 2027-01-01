from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="e4a91cd040cbdbe121d2691b9c84b0b7668cddc0d33ca6e55bd3271b798a48b5"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='828d4be4b40e206f6079a2b4467e097e046629a3ec379829d42ff8cd9e26cf47'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('JOINS.md','joins.py','test_joins.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
