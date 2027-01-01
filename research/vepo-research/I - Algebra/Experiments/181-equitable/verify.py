from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='0a3eeab0c32e28c7fc06c5c84da2f8f12dbad24117b1a22455eb527aea0ec346'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='15e2e3a66a1f26dc79faaaf6e1a3f35c6e9120354286a038f1181629eede2500'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('EQUITABLE.md','equitable.py','test_equitable.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
