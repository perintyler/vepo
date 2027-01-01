from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='a75dd0122d727480de9d807860875ae20f7d0a4d46e3befa65c776cd8e3d8f30'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='81053fccf4b5f332a183a216515dab726075ec6ab23bfcceea0002258770ae4f'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('MIXED.md','mixed.py','test_mixed.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
