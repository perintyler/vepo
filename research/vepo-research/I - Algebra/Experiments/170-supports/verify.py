from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='ca0a6d4542074cac90a54ccb317c4b9cdadb34c09176d454b65b73a1b962d277'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='51945c4b3fca3fab81e000653418f608ca0a3ade1887301a474dfd43ef2205f3'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SUPPORTS.md','supports.py','test_supports.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
