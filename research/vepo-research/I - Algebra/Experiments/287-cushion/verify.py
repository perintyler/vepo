from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='40d78ab5a5c6c7cfee946871271b7a2d1fe0bace13d7065292237a3ce5cf0c19'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='13335384314c4804a7f9d68dc3ebf892838547fbbbcd3634e9f165e09ffcd998'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CUSHION.md','cushion.py','test_cushion.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
