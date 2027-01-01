from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='8dc284af68d36ddb5fdf19e37326b5301de3d83e49e84674da5c9b5577b9124e'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='cc93d6f18f17b31b23b43a1abbaeb3dce6b7e1d58c22f313fb58e59bfa4f4b10'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TOMOGRAPHY.md','test_tomography.py','tomography.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
