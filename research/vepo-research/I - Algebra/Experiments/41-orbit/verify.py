from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ORBIT_PLAN.md','orbit_plan.py','test_orbit_plan.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
