from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='8f541a19bf08a104f0c120415e67204ddc7285676112804a5faa715f17e23b59'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='2ec02a83bccdd1445c5dd75161c354a05db06a1fbec62ecfd3f45a91775ee568'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CROSSED.md','crossed.py','test_crossed.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
