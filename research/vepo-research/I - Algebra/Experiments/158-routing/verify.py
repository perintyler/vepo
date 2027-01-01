from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='81053fccf4b5f332a183a216515dab726075ec6ab23bfcceea0002258770ae4f'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='2bfabdefe84f25d52c78984168d0eb5857554200e613bea8123a7a0abd8496c0'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ROUTING.md','routing.py','test_routing.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
