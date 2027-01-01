from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="e2177909b10bdfaca5009ba2e6390d141c1f09b5fe9bfdb7afb74b56906bac69"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='55c7bd8b67687736439b5a403c075c59046e0b1f3a5141f54a48cab6745e6f97'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TEAMS.md','teams.py','test_teams.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
