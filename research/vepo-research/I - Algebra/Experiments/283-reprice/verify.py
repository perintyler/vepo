from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='46f0c4cd99cb5494c28eca3191b7e3c988b46d8bbcdcf67fa35c60d0ad20b6e2'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='95bb8be0e8fe9c41bb211251749e0b34495fbddfa2a83ad7bb3daf0f0851048a'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('GUARDPLAN.md','guardplan.py','test_guardplan.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
