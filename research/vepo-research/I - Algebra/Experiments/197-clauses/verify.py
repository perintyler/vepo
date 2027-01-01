from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='972f44f55caaa3b1bb865e2604289f9ce28ba185931cbd611c068bb78e1446c0'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='83945bea582da3cab3e2b87c87cf212a863c8fef607d7d9097244fd30dbe89b9'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CLAUSES.md','clauses.py','test_clauses.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
