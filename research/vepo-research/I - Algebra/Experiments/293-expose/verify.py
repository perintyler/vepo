from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='d5a885a7fdde764e8417db4eb360743f7d1fcd0dc8acbd37df86259005ca99e1'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='55c950b6fe578ad5d54759a72378978bd67b13ed32f03ec28ce77e9ffd6f73c8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('EXPOSE.md','expose.py','test_expose.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
