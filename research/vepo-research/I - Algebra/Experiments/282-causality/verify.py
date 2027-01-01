from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='95bb8be0e8fe9c41bb211251749e0b34495fbddfa2a83ad7bb3daf0f0851048a'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='2120f673e738721b8a95828eec5c0711a1cefbf142ced599290ce742a070dbec'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CAUSALITY.md','causality.py','test_causality.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
