from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='13335384314c4804a7f9d68dc3ebf892838547fbbbcd3634e9f165e09ffcd998'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='daf528b82762e7039777b762451153fd23cc99c1b7a37f26accbc8f0cf904c44'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('THICKET.md','test_thicket.py','thicket.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
