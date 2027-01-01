from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="41a84357af3b5be4e7e5384e40860113fec63f915ecadc8d6cbd913b9277eed3"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='4ecfcfc6d2c8094cf4166be971bf90a4b27fdf9c0e4824fffe44085c1f6b15ef'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PROTOCOL.md','protocol.py','test_protocol.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
