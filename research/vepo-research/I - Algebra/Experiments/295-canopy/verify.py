from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='0f67ef787de4d3780405b6f8c11a1619ca9cb70e6ab02b26da8de6e75ad482ed'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='a803c6b54f1b39d2b694c595aac00096d5d02d24a59336be6ae47dbbdeaa6a28'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CANOPY.md','canopy.py','test_canopy.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
