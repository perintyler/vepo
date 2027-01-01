from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='f034d8f3c8746da832233c855a58a1836592db4a6ca55e59931da727f611469e'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='aae64ead9d6bbc7c490221c0c1d879320d000041e8f0a48d61e43d40f28d63b8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('EVIDENCE.md','evidence.py','test_evidence.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
