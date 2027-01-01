from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='9ebc47c413dfc2b5ae18ff739b0d5556a6a708f6696714b9b5cf774a2b95bb31'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fd950444a8a0d016bd092fbf528102f482690a0d9a6ffe498767a097654a1386'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LANES.md','lanes.py','test_lanes.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
