from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='2db1100a0eb7cd466ea28ac886b4303c3f161c4c43478f8b12c5f987c9185cf4'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='0278cdfadff54a1b1955d01fb73eb53b2a93026dc8cce8cefaf20216d15cbfa2'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ORCHARD.md','orchard.py','test_orchard.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
