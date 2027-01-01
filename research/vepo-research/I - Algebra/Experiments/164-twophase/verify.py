from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='2931ea74e8eefd1a1a771b9550ce2b6d85f3215cedb7855c8fb4201f79272625'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='54a6550681ef9e96dbd7c6da50a7fb60c4e4242f6e91af17db61ebd2065849b9'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TWOPHASE.md','test_twophase.py','twophase.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
