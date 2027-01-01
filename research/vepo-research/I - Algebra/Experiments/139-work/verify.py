from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='08f62dce125847e728cc1972923200f017c21ae40352f4b05278e3c3875591ac'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='3bf24262eae1927bf23697ba5a362dc7d87c1bf18345f3c908c22c91d701298e'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('WORK.md','test_work.py','work.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
