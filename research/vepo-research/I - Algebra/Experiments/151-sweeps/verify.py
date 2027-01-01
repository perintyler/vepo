from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='a8f5d93dc0b020d91cd29bbd408c14c4be5132e5c3b74223a2deb7541ecbe790'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='100af3655c386483d7e86e16f70c8bb6a3e8b5db7f6ff4f325433d4d9a08880c'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SWEEPS.md','sweeps.py','test_sweeps.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
