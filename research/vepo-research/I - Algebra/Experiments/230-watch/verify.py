from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='fa345843a25b661f95b0a06cec9b85859bb9c6de21aa0ee22199c8af193c584b'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f78c0f0c6420ac28aff5b6f1793c5dea6477a162f95e681b7dc26af3bfbec299'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('WATCH.md','test_watch.py','watch.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
