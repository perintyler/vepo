from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='fd10cbefce702b8d257a21f76b1804316d3eafec16c7de19ea904305d04aa943'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='93ff64f660e013c1ab0ba28f430d7e64ca4ef474e5a4a587fb8eef01032365dd'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SYNCPRICE.md','syncprice.py','test_syncprice.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
