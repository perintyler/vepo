from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="4ecfcfc6d2c8094cf4166be971bf90a4b27fdf9c0e4824fffe44085c1f6b15ef"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='31c9d796a8e89c6198bd4ae3f69ee1fa38e7cbf7df4b0a9dec1f6bf99e7392a9'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CONSENSUS.md','consensus.py','test_consensus.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
