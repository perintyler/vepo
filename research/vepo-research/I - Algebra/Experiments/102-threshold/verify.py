from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="30b056c78e1644811977aae7d72041bceeed60449e17f0d261212f321f3048dc"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='1cb3c185c73c671b8eb9546208b842784cdafc6c32a0b2ed4baec7b3d917fd4b'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('THRESHOLD.md','threshold.py','test_threshold.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
