from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="9a11b177e8f1dbfc02d90e80b135430e93210a8be38b6a3e0e7f460eb1fd4067"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='5b1e155ae29b424422bdffb3f6875ffeeae1939aeb2d837f774d719ed47d7d9b'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CHOOSE.md','choose.py','test_choose.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
