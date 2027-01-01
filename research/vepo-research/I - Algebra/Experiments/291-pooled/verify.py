from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='5826780566d717e09262121ae300043322470493b6c1de61004352cb779d7612'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='722c217de671b6b651dadd3bc1f550605c99511a8c2c35f5b497f816442858a4'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('POOLED.md','pooled.py','test_pooled.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
