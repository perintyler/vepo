from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='85a0397ad5ae8b3b6fbb59bef3d33b5d5b200c252bf68a6f95b3a927b667c5c0'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='d534b39bba047e0d58e477ece51b6b2f1b72ab22b2725ef4d13ea985681d2e44'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CUTCURVE.md','cutcurve.py','test_cutcurve.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
