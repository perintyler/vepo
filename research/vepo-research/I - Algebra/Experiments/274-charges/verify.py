from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='25baadef72ba65fcd359b2436690a0d02857abdbe44d263bb7d8fc15093f12b8'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fce7bb597de2b45c2a2cbb40302388f300caaa4f3d3e47d3c2c580c77c9925b0'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CHARGES.md','charges.py','test_charges.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
