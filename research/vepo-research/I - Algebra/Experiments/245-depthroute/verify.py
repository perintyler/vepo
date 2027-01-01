from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='2c5aa06ef1e0a944ef72a4de6a4eb14aee34f29437657e5cfe25eb8c42d8b265'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='87a6f08c05c8d8324b799b1d5d23bec37905a9c02e6dfd5d58dd4f18f6ddd9b8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('DEPTHROUTE.md','depthroute.py','test_depthroute.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
