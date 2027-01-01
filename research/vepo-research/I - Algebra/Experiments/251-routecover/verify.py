from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='6fd97900d2ecfb880df462abc23cf86e90ef6743e487805b120a55a209cff316'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='85a0397ad5ae8b3b6fbb59bef3d33b5d5b200c252bf68a6f95b3a927b667c5c0'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ROUTECOVER.md','routecover.py','test_routecover.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
