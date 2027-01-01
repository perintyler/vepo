from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="1da6923eb1d101038e8e05bab188e9b770059c0b2ee7457f85763548062f2ee1"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f0c61fef8ca09f8649de42532afb2e1668b14df4054832629c8bd792495e460c'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('FRAME.md','frame.py','test_frame.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
