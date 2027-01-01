from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='17786ce9788a1a57d99c85b9076dbaae988cfd1d42ac901d4bdb19b31ac87b39'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='5798169393707db21656f7f813e370c7070e24f31b6bd1278e49d07932b297a8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('RETURNING.md','returning.py','test_returning.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
