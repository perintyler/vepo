from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='78bc261911acefd087c7339457cb9779c18d8997614995e42cbb56b89827441b'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='7021cbc931679052ec4e0cf5f46dd0be8ace46f0dd818522cf57bbb16fe4b2c1'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BROADCAST.md','broadcast.py','test_broadcast.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
