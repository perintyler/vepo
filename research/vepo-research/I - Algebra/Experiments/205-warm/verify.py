from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='d2f92efbc5d831978beebb22cafc9ce2352f1adfd930b385c89abd29946668b4'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f417e819b5369eb06256fa74f2e0f0c2daa8c78c56e15bc32759f072cdbde069'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('WARM.md','test_warm.py','warm.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
