from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="650702f6fcd01f20caff3d09819165257c810297580857a2fc06985c32340327"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='369673f13e520642ae93f0b4a9a65c579eb5e401caaf72a01680b8601fb5add8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BINARY_NORMAL.md','binary_normal.py','test_binary_normal.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
