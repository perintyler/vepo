from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='a3381058b3aba2030a63cf8719933fe87fb1eac97f08b124c7c64d6933c3e5eb'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='6243f8f5cb7afaf42b6264e3dbb288fde9a2f19a909c7eaa9665f2830cca840b'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TIEBOXES.md','test_tieboxes.py','tieboxes.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
