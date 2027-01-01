from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='f4151b263986b27aeac6c7cf7c95520340380d983dbea3d399b531fa36ab9a4b'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='c4974f60a99510dc732b99814520b4a65d1fdafcb2eb203c3b54bab0030bb155'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SHORTEST.md','shortest.py','test_shortest.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
